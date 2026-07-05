import asyncio
import json
import logging
from datetime import datetime, timezone
import websockets

from hiradianbot.commands.base import CommandContext, CommandRegistry
from hiradianbot.config import Settings
from hiradianbot.db import Database
from hiradianbot.models import ChatMessage
from hiradianbot.moderation.actions import ActionExecutor
from hiradianbot.moderation.detector import ModerationEngine
from hiradianbot.services.discord import DiscordAlerts
from hiradianbot.services.twitch import TwitchAPI

log = logging.getLogger(__name__)
WS_URL = "wss://eventsub.wss.twitch.tv/ws?keepalive_timeout_seconds=30"


class EventSubClient:
    def __init__(self, settings: Settings, db: Database, twitch: TwitchAPI,
                 engine: ModerationEngine, executor: ActionExecutor,
                 commands: CommandRegistry, discord: DiscordAlerts):
        self.settings = settings
        self.db = db
        self.twitch = twitch
        self.engine = engine
        self.executor = executor
        self.commands = commands
        self.discord = discord

    async def run_forever(self) -> None:
        url = WS_URL
        while True:
            try:
                async with websockets.connect(url, ping_interval=None) as ws:
                    url = WS_URL
                    async for raw in ws:
                        payload = json.loads(raw)
                        msg_type = payload.get("metadata", {}).get("message_type")
                        if msg_type == "session_welcome":
                            session_id = payload["payload"]["session"]["id"]
                            await self._subscribe(session_id)
                            if self.settings.auto_introduce:
                                await self.twitch.send_chat(self.settings.intro_message)
                        elif msg_type == "notification":
                            await self._handle_notification(payload["payload"])
                        elif msg_type == "session_reconnect":
                            url = payload["payload"]["session"]["reconnect_url"]
                            break
                        elif msg_type == "revocation":
                            log.error("EventSub revocation: %s", payload)
            except Exception:
                log.exception("EventSub connection failed; reconnecting")
                await asyncio.sleep(5)

    async def _subscribe(self, session_id: str) -> None:
        b = self.settings.twitch_broadcaster_user_id
        m = self.settings.twitch_moderator_user_id
        u = self.settings.twitch_bot_user_id
        subscriptions = [
            ("channel.chat.message", "1", {"broadcaster_user_id": b, "user_id": u}),
            ("channel.follow", "2", {"broadcaster_user_id": b, "moderator_user_id": m}),
            ("channel.raid", "1", {"to_broadcaster_user_id": b}),
            ("stream.online", "1", {"broadcaster_user_id": b}),
            ("stream.offline", "1", {"broadcaster_user_id": b}),
            ("channel.suspicious_user.message", "1", {"broadcaster_user_id": b, "moderator_user_id": m}),
        ]
        for event_type, version, condition in subscriptions:
            try:
                await self.twitch.subscribe_event(session_id, event_type, version, condition)
                log.info("Subscribed to %s", event_type)
            except Exception:
                log.exception("Could not subscribe to %s", event_type)

    async def _handle_notification(self, data: dict) -> None:
        event_type = data["subscription"]["type"]
        event = data["event"]
        if event_type == "channel.chat.message":
            await self._handle_chat(event)
        elif event_type == "channel.follow":
            if self.engine.record_follow():
                await self.discord.send("Possible follow attack", "Follow-rate threshold exceeded. Attack mode enabled.", "critical")
                await self.twitch.set_shield_mode(True)
        elif event_type == "channel.raid":
            await self.twitch.send_chat(f"🎉 Welcome raiders from {event.get('from_broadcaster_user_name', 'our friends')}! 💜")
        elif event_type == "stream.offline" and self.settings.offline_shield_mode:
            await asyncio.sleep(300)
            await self.twitch.set_shield_mode(True)
        elif event_type == "stream.online" and self.settings.offline_shield_mode:
            await self.twitch.set_shield_mode(False)
        elif event_type == "channel.suspicious_user.message":
            await self.discord.send("Twitch suspicious-user signal", f"User: {event.get('user_name')}\nMessage: {event.get('message', {}).get('text', '')}")

    async def _handle_chat(self, event: dict) -> None:
        badges = {b.get("set_id") for b in event.get("badges", [])}
        msg = ChatMessage(
            message_id=event["message_id"],
            user_id=event["chatter_user_id"],
            user_login=event["chatter_user_login"],
            user_name=event["chatter_user_name"],
            text=event["message"]["text"],
            broadcaster_user_id=event["broadcaster_user_id"],
            is_mod="moderator" in badges,
            is_broadcaster="broadcaster" in badges,
            is_vip="vip" in badges,
            is_subscriber="subscriber" in badges,
            timestamp=datetime.now(timezone.utc),
        )
        ctx = CommandContext(msg, [], self.db, self.twitch)
        if await self.commands.dispatch(ctx):
            return
        enabled = self.db.get_setting("monitoring_enabled", str(self.settings.monitoring_enabled).lower()) == "true"
        if enabled:
            decision = self.engine.evaluate(msg)
            await self.executor.execute(msg, decision)

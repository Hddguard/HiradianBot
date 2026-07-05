import logging

from hiradianbot.config import Settings
from hiradianbot.db import Database
from hiradianbot.models import Action, ChatMessage, ModerationDecision
from hiradianbot.services.discord import DiscordAlerts
from hiradianbot.services.twitch import TwitchAPI

log = logging.getLogger(__name__)


class ActionExecutor:
    def __init__(self, settings: Settings, db: Database, twitch: TwitchAPI, discord: DiscordAlerts):
        self.settings = settings
        self.db = db
        self.twitch = twitch
        self.discord = discord

    async def execute(self, msg: ChatMessage, decision: ModerationDecision) -> None:
        if decision.action == Action.NONE:
            return

        reason = decision.reason
        try:
            if decision.action == Action.DELETE:
                await self.twitch.delete_message(msg.message_id)
            elif decision.action == Action.TIMEOUT:
                await self.twitch.delete_message(msg.message_id)
                await self.twitch.ban_user(msg.user_id, reason, self.settings.timeout_seconds)
            elif decision.action == Action.BAN:
                await self.twitch.delete_message(msg.message_id)
                await self.twitch.ban_user(msg.user_id, reason)
        except Exception:
            log.exception("Moderation action failed for %s", msg.user_login)

        self.db.log_incident(
            user_id=msg.user_id,
            user_login=msg.user_login,
            message_id=msg.message_id,
            message_text=msg.text,
            score=decision.score,
            action=decision.action.value,
            reason=reason,
        )
        await self.discord.send(
            "HiradianBot moderation alert",
            f"**User:** {msg.user_name} (`{msg.user_login}`)\n"
            f"**Score:** {decision.score}\n**Action:** {decision.action.value}\n"
            f"**Reason:** {reason}\n**Message:** {msg.text[:1000]}",
            severity="critical" if decision.score >= self.settings.ban_score else "warning",
        )

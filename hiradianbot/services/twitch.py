import logging
from typing import Any
import httpx

from hiradianbot.config import Settings

log = logging.getLogger(__name__)


class TwitchAPI:
    BASE = "https://api.twitch.tv/helix"
    TOKEN_URL = "https://id.twitch.tv/oauth2/token"

    def __init__(self, settings: Settings):
        self.settings = settings
        self.access_token = settings.twitch_access_token

    @property
    def headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Client-Id": self.settings.twitch_client_id,
            "Content-Type": "application/json",
        }

    async def _request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.request(method, f"{self.BASE}{path}", headers=self.headers, **kwargs)
            if response.status_code == 401 and self.settings.twitch_refresh_token:
                await self.refresh_access_token()
                response = await client.request(method, f"{self.BASE}{path}", headers=self.headers, **kwargs)
            response.raise_for_status()
            return response

    async def refresh_access_token(self) -> None:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(self.TOKEN_URL, params={
                "grant_type": "refresh_token",
                "refresh_token": self.settings.twitch_refresh_token,
                "client_id": self.settings.twitch_client_id,
                "client_secret": self.settings.twitch_client_secret,
            })
            response.raise_for_status()
            data = response.json()
            self.access_token = data["access_token"]
            log.info("Twitch access token refreshed in memory")

    async def send_chat(self, message: str, reply_parent_message_id: str | None = None) -> None:
        body = {
            "broadcaster_id": self.settings.twitch_broadcaster_user_id,
            "sender_id": self.settings.twitch_bot_user_id,
            "message": message[:500],
        }
        if reply_parent_message_id:
            body["reply_parent_message_id"] = reply_parent_message_id
        await self._request("POST", "/chat/messages", json=body)

    async def delete_message(self, message_id: str) -> None:
        await self._request("DELETE", "/moderation/chat", params={
            "broadcaster_id": self.settings.twitch_broadcaster_user_id,
            "moderator_id": self.settings.twitch_moderator_user_id,
            "message_id": message_id,
        })

    async def ban_user(self, user_id: str, reason: str, duration: int | None = None) -> None:
        data: dict[str, Any] = {"user_id": user_id, "reason": reason[:500]}
        if duration is not None:
            data["duration"] = duration
        await self._request("POST", "/moderation/bans", params={
            "broadcaster_id": self.settings.twitch_broadcaster_user_id,
            "moderator_id": self.settings.twitch_moderator_user_id,
        }, json={"data": data})

    async def warn_user(self, user_id: str, reason: str) -> None:
        await self._request("POST", "/moderation/warnings", params={
            "broadcaster_id": self.settings.twitch_broadcaster_user_id,
            "moderator_id": self.settings.twitch_moderator_user_id,
        }, json={"data": {"user_id": user_id, "reason": reason[:500]}})

    async def set_shield_mode(self, active: bool) -> None:
        await self._request("PUT", "/moderation/shield_mode", params={
            "broadcaster_id": self.settings.twitch_broadcaster_user_id,
            "moderator_id": self.settings.twitch_moderator_user_id,
        }, json={"is_active": active})

    async def create_clip(self) -> str | None:
        response = await self._request("POST", "/clips", params={
            "broadcaster_id": self.settings.twitch_broadcaster_user_id,
        })
        data = response.json().get("data", [])
        return data[0].get("edit_url") if data else None

    async def subscribe_event(self, session_id: str, event_type: str, version: str,
                              condition: dict[str, str]) -> None:
        body = {
            "type": event_type,
            "version": version,
            "condition": condition,
            "transport": {"method": "websocket", "session_id": session_id},
        }
        await self._request("POST", "/eventsub/subscriptions", json=body)

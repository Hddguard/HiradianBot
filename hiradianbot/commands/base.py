from dataclasses import dataclass
from time import monotonic
from typing import Awaitable, Callable

from hiradianbot.db import Database
from hiradianbot.models import ChatMessage
from hiradianbot.services.twitch import TwitchAPI


@dataclass(slots=True)
class CommandContext:
    message: ChatMessage
    args: list[str]
    db: Database
    twitch: TwitchAPI

    async def reply(self, text: str) -> None:
        await self.twitch.send_chat(text, self.message.message_id)


Handler = Callable[[CommandContext], Awaitable[None]]


class CommandRegistry:
    def __init__(self):
        self.handlers: dict[str, Handler] = {}
        self.cooldowns: dict[str, float] = {}
        self.last_used: dict[str, float] = {}

    def command(self, name: str, cooldown: float = 5.0):
        def decorator(fn: Handler) -> Handler:
            key = name.lower()
            self.handlers[key] = fn
            self.cooldowns[key] = cooldown
            return fn
        return decorator

    async def dispatch(self, ctx: CommandContext) -> bool:
        content = ctx.message.text.strip()
        if not content.startswith("!"):
            return False
        parts = content[1:].split()
        if not parts:
            return False
        command = parts[0].lower()
        handler = self.handlers.get(command)
        if not handler:
            return False
        now = monotonic()
        if now - self.last_used.get(command, 0) < self.cooldowns.get(command, 0):
            return True
        self.last_used[command] = now
        ctx.args[:] = parts[1:]
        ctx.db.log_command(command, ctx.message.user_id, ctx.message.user_login)
        await handler(ctx)
        return True

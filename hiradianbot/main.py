import asyncio
import logging

from hiradianbot.commands.admin import register_admin
from hiradianbot.commands.base import CommandRegistry
from hiradianbot.commands.fun import register_fun
from hiradianbot.commands.community import register_community
from hiradianbot.commands.utilities import register_utilities
from hiradianbot.config import Settings
from hiradianbot.db import Database
from hiradianbot.eventsub import EventSubClient
from hiradianbot.moderation.actions import ActionExecutor
from hiradianbot.moderation.detector import ModerationEngine
from hiradianbot.services.discord import DiscordAlerts
from hiradianbot.services.twitch import TwitchAPI


async def main() -> None:
    settings = Settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    db = Database(settings.database_path)
    twitch = TwitchAPI(settings)
    discord = DiscordAlerts(settings.discord_webhook_url, settings.discord_alerts_enabled)
    engine = ModerationEngine(settings)
    executor = ActionExecutor(settings, db, twitch, discord)
    registry = CommandRegistry()
    register_admin(registry)
    register_fun(registry)
    register_community(registry)
    register_utilities(registry)
    client = EventSubClient(settings, db, twitch, engine, executor, registry, discord)
    await client.run_forever()


def cli() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    cli()

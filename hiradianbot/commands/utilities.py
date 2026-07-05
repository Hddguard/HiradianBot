import asyncio
from hiradianbot.commands.base import CommandContext, CommandRegistry


def register_utilities(registry: CommandRegistry) -> None:
    @registry.command("clip", cooldown=30)
    async def clip(ctx: CommandContext):
        try:
            url = await ctx.twitch.create_clip()
            if url:
                await ctx.reply(f"🎬 Clip creation started: {url}")
            else:
                await ctx.reply("🎬 Twitch accepted the clip request, but no URL was returned.")
        except Exception:
            await ctx.reply("🎬 I couldn't create a clip right now.")

    @registry.command("break", cooldown=2)
    async def break_timer(ctx: CommandContext):
        if not (ctx.message.is_mod or ctx.message.is_broadcaster):
            return
        try:
            minutes = int(ctx.args[0]) if ctx.args else 5
        except ValueError:
            await ctx.reply("☕ Usage: !break <minutes>")
            return
        minutes = max(1, min(minutes, 180))
        await ctx.reply(f"☕ Break started for {minutes} minute(s). HiradianBot is guarding the snacks.")

        async def announce_return():
            await asyncio.sleep(minutes * 60)
            await ctx.twitch.send_chat("☕ Break timer finished — welcome back! 💜")

        asyncio.create_task(announce_return())

    @registry.command("adtime", cooldown=2)
    async def adtime(ctx: CommandContext):
        if not (ctx.message.is_mod or ctx.message.is_broadcaster):
            return
        try:
            seconds = int(ctx.args[0]) if ctx.args else 60
        except ValueError:
            await ctx.reply("📺 Usage: !adtime <seconds>")
            return
        seconds = max(10, min(seconds, 300))
        await ctx.reply(f"📺 Ad timer started for {seconds} seconds.")

        async def announce_end():
            await asyncio.sleep(seconds)
            await ctx.twitch.send_chat("📺 Ad timer finished. Welcome back, everyone! 💜")

        asyncio.create_task(announce_end())

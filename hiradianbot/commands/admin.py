from hiradianbot.commands.base import CommandContext, CommandRegistry


def _authorised(ctx: CommandContext) -> bool:
    return ctx.message.is_mod or ctx.message.is_broadcaster


def register_admin(registry: CommandRegistry) -> None:
    @registry.command("hirenstart", cooldown=1)
    async def start(ctx: CommandContext):
        if not _authorised(ctx):
            return
        ctx.db.set_setting("monitoring_enabled", "true")
        await ctx.reply("🛡️ HiradianBot monitoring activated. I'll keep an eye on chat.")

    @registry.command("hirenstop", cooldown=1)
    async def stop(ctx: CommandContext):
        if not _authorised(ctx):
            return
        ctx.db.set_setting("monitoring_enabled", "false")
        await ctx.reply("💤 HiradianBot monitoring paused. Commands remain available.")

    @registry.command("shield", cooldown=2)
    async def shield(ctx: CommandContext):
        if not _authorised(ctx):
            return
        if not ctx.args or ctx.args[0].lower() not in {"on", "off"}:
            await ctx.reply("Usage: !shield on|off")
            return
        active = ctx.args[0].lower() == "on"
        await ctx.twitch.set_shield_mode(active)
        await ctx.reply(f"🛡️ Shield Mode {'activated' if active else 'deactivated'}.")

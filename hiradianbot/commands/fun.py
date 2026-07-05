import random
import re
from hiradianbot.commands.base import CommandContext, CommandRegistry

EIGHT_BALL = [
    "Absolutely. Suspiciously absolutely. 🎱", "The outlook is good 😄", "Ask again after snacks. 🎱",
    "Nope. HiradianBot has spoken.", "Signs point to yes! ✨", "I would not bet the keyboard on it. 🎱",
]
RICH = [
    "🐢 Rich is plotting something. Nobody knows what. Nobody is safe.",
    "🐢 Rich gives today's stream 4.7 lettuce leaves out of 5.",
    "🐢 Rich refuses to comment without his lawyer present.",
    "🐢 Rich's mood: suspiciously judgemental.",
]
DAD_JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs. 😄",
    "I only know 25 letters of the alphabet. I don't know y.",
    "What do you call fake spaghetti? An impasta. 🍝",
]


def register_fun(registry: CommandRegistry) -> None:
    @registry.command("coinflip", cooldown=3)
    async def coinflip(ctx: CommandContext):
        await ctx.reply(f"🪙 {random.choice(['HEADS!', 'TAILS!', 'The coin rolled under the sofa.'])}")

    @registry.command("dice", cooldown=3)
    async def dice(ctx: CommandContext):
        spec = ctx.args[0].lower() if ctx.args else "1d6"
        if spec.isdigit():
            spec = f"1d{spec}"
        match = re.fullmatch(r"(\d{1,2})d(\d{1,4})", spec)
        if not match:
            await ctx.reply("🎲 Use !dice, !dice 20, or !dice 2d6.")
            return
        count, sides = map(int, match.groups())
        if count > 20 or sides < 2 or sides > 1000:
            await ctx.reply("🎲 Nice try 😄 Limits: max 20 dice and 2–1000 sides.")
            return
        rolls = [random.randint(1, sides) for _ in range(count)]
        await ctx.reply(f"🎲 {ctx.message.user_name} rolled {', '.join(map(str, rolls))} — total {sum(rolls)}.")

    @registry.command("8ball", cooldown=5)
    async def eight_ball(ctx: CommandContext):
        await ctx.reply(random.choice(EIGHT_BALL))

    @registry.command("roll", cooldown=3)
    async def roll(ctx: CommandContext):
        value = random.randint(1, 100)
        ctx.db.record_roll(ctx.message.user_id, ctx.message.user_login, value)
        suffix = " LEGENDARY! ✨" if value >= 95 else " 💀" if value <= 5 else ""
        await ctx.reply(f"🎲 {ctx.message.user_name} rolled {value}/100.{suffix}")

    @registry.command("rollstats", cooldown=5)
    async def rollstats(ctx: CommandContext):
        s = ctx.db.get_stats(ctx.message.user_id, ctx.message.user_login)
        average = (s["roll_total"] / s["rolls"]) if s["rolls"] else 0
        await ctx.reply(f"🎲 {ctx.message.user_name}: {s['rolls']} rolls, avg {average:.1f}, best {s['best_roll'] or '-'}, worst {s['worst_roll'] or '-' }.")

    @registry.command("hug", cooldown=5)
    async def hug(ctx: CommandContext):
        target = ctx.args[0] if ctx.args else "chat"
        await ctx.reply(f"🤗 {ctx.message.user_name} gives {target} a huge hug! Certified 100% safe by HiradianBot.")

    @registry.command("bonk", cooldown=5)
    async def bonk(ctx: CommandContext):
        target = ctx.args[0] if ctx.args else "the air"
        await ctx.reply(random.choice([
            f"🔨 BONK! {target} has been bonked. Paperwork pending.",
            f"🔨 {target} receives precisely 7.3 newtons of disappointment.",
        ]))

    @registry.command("slap", cooldown=5)
    async def slap(ctx: CommandContext):
        target = ctx.args[0] if ctx.args else "themselves"
        weapon = random.choice(["trout", "baguette", "pillow", "wet sock", "rubber chicken", "keyboard", "Sims 2 expansion box"])
        await ctx.reply(f"🐟 {ctx.message.user_name} slaps {target} with a suspiciously aerodynamic {weapon}.")

    @registry.command("lurk", cooldown=5)
    async def lurk(ctx: CommandContext):
        await ctx.reply(f"👀 {ctx.message.user_name} slips quietly into the shadows. Enjoy your lurk! 💜")

    @registry.command("unlurk", cooldown=5)
    async def unlurk(ctx: CommandContext):
        await ctx.reply(f"🎉 {ctx.message.user_name} emerges from the shadows! Welcome back!")

    @registry.command("rich", cooldown=5)
    async def rich(ctx: CommandContext):
        await ctx.reply(random.choice(RICH))

    @registry.command("dadjoke", cooldown=10)
    async def dadjoke(ctx: CommandContext):
        await ctx.reply(random.choice(DAD_JOKES))

    @registry.command("points", cooldown=5)
    async def points(ctx: CommandContext):
        s = ctx.db.get_stats(ctx.message.user_id, ctx.message.user_login)
        await ctx.reply(f"💰 {ctx.message.user_name} has {s['points']} Hiradian Coins.")

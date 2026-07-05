import random
from dataclasses import dataclass
from hiradianbot.commands.base import CommandContext, CommandRegistry


@dataclass
class DuelChallenge:
    challenger_id: str
    challenger_login: str
    target_login: str


TRIVIA = [
    ("Which planet has the shortest day in the Solar System?", "jupiter"),
    ("What programming language is HiradianBot written in?", "python"),
    ("How many sides does a standard d20 have?", "20"),
    ("What animal is Rich?", "turtle"),
]


def register_community(registry: CommandRegistry) -> None:
    challenges: dict[str, DuelChallenge] = {}
    current_trivia: dict[str, str | None] = {"answer": None}
    raffle_open = {"value": False}
    raffle_users: dict[str, str] = {}

    @registry.command("duel", cooldown=3)
    async def duel(ctx: CommandContext):
        if not ctx.args:
            await ctx.reply("⚔️ Usage: !duel @user")
            return
        target = ctx.args[0].lstrip("@").lower()
        if target == ctx.message.user_login.lower():
            await ctx.reply("⚔️ You challenge yourself. You win. You also lose. Awkward.")
            return
        challenges[target] = DuelChallenge(ctx.message.user_id, ctx.message.user_login, target)
        await ctx.reply(f"⚔️ {ctx.message.user_name} challenges @{target}! Type !accept to fight.")

    @registry.command("accept", cooldown=3)
    async def accept(ctx: CommandContext):
        challenge = challenges.pop(ctx.message.user_login.lower(), None)
        if not challenge:
            await ctx.reply("⚔️ No duel challenge is waiting for you.")
            return
        challenger_wins = random.choice([True, False])
        if challenger_wins:
            winner_id, winner_login = challenge.challenger_id, challenge.challenger_login
            loser_id, loser_login = ctx.message.user_id, ctx.message.user_login
        else:
            winner_id, winner_login = ctx.message.user_id, ctx.message.user_login
            loser_id, loser_login = challenge.challenger_id, challenge.challenger_login
        ctx.db.record_duel(winner_id, winner_login, loser_id, loser_login)
        mishap = random.choice(["trips over a capybara", "drops the sword dramatically", "gets distracted by snacks", "is defeated by suspicious physics"])
        await ctx.reply(f"⚔️ @{loser_login} {mishap}. 👑 @{winner_login} wins and earns 25 Hiradian Coins!")

    @registry.command("duelstats", cooldown=5)
    async def duelstats(ctx: CommandContext):
        s = ctx.db.get_stats(ctx.message.user_id, ctx.message.user_login)
        await ctx.reply(f"⚔️ {ctx.message.user_name}: {s['duel_wins']} wins, {s['duel_losses']} losses.")

    @registry.command("trivia", cooldown=10)
    async def trivia(ctx: CommandContext):
        question, answer = random.choice(TRIVIA)
        current_trivia["answer"] = answer
        await ctx.reply(f"🧠 Trivia: {question} Answer with !answer <answer>")

    @registry.command("answer", cooldown=1)
    async def answer(ctx: CommandContext):
        expected = current_trivia.get("answer")
        if not expected:
            await ctx.reply("🧠 No trivia question is active right now.")
            return
        supplied = " ".join(ctx.args).strip().lower()
        if supplied == expected:
            current_trivia["answer"] = None
            ctx.db.record_trivia_correct(ctx.message.user_id, ctx.message.user_login, 10)
            await ctx.reply(f"🎉 Correct, {ctx.message.user_name}! +10 Hiradian Coins.")
        else:
            await ctx.reply("🧠 Not quite. Keep trying!")

    @registry.command("leaderboard", cooldown=10)
    async def leaderboard(ctx: CommandContext):
        rows = ctx.db.leaderboard(5)
        if not rows:
            await ctx.reply("🏆 No leaderboard entries yet.")
            return
        text = " | ".join(f"{i+1}. {r['user_login']} {r['points']}" for i, r in enumerate(rows))
        await ctx.reply(f"🏆 Hiradian Coins: {text}")

    @registry.command("raffle", cooldown=2)
    async def raffle(ctx: CommandContext):
        if not (ctx.message.is_mod or ctx.message.is_broadcaster):
            return
        action = ctx.args[0].lower() if ctx.args else "status"
        if action == "start":
            raffle_users.clear()
            raffle_open["value"] = True
            await ctx.reply("🎟️ Raffle opened! Type !join to enter.")
        elif action == "draw":
            if not raffle_users:
                await ctx.reply("🎟️ Nobody entered the raffle yet.")
                return
            winner = random.choice(list(raffle_users.values()))
            raffle_open["value"] = False
            await ctx.reply(f"🎉 Raffle winner: @{winner}! Congratulations!")
        elif action == "close":
            raffle_open["value"] = False
            await ctx.reply("🎟️ Raffle closed.")
        else:
            await ctx.reply(f"🎟️ Raffle is {'open' if raffle_open['value'] else 'closed'} with {len(raffle_users)} entries.")

    @registry.command("join", cooldown=1)
    async def join(ctx: CommandContext):
        if not raffle_open["value"]:
            await ctx.reply("🎟️ There is no open raffle right now.")
            return
        raffle_users[ctx.message.user_id] = ctx.message.user_login
        await ctx.reply(f"🎟️ {ctx.message.user_name} joined the raffle!")

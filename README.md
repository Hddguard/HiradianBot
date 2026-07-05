# HiradianBot

HiradianBot is a self-hosted Twitch moderation, anti-spam, raid-protection, utility, and community-fun bot.

It is designed as a private replacement for the practical parts of large moderation bots: monitor chat, detect suspicious behaviour, react to follow bursts and coordinated spam, integrate with Twitch Shield Mode, keep an audit log, notify moderators in Discord, and provide lightweight community commands.

> Status: **v0.1 foundation build**. The project is runnable and tested, but production deployment still requires Twitch application credentials, bot/mod permissions, OAuth scopes, and tuning against the real channel's traffic.

## Features

### Security and moderation

- Twitch EventSub WebSocket connection
- Chat message monitoring
- Scam phrase detection
- Suspicious link/domain scoring
- Repeated-message spam detection
- Coordinated identical-message detection across accounts
- ASCII/symbol spam detection
- Unicode and basic leetspeak normalization
- Follow-burst detection
- Attack mode with stricter scoring
- Automatic message deletion
- Automatic timeout
- Automatic ban
- Twitch Shield Mode integration
- Suspicious-user EventSub alerts
- Stream online/offline awareness
- Optional offline Shield Mode
- SQLite incident audit trail
- Optional Discord webhook alerts

### Stream/community utilities

- Automatic bot introduction
- Raid welcome message
- `!hirenstart` / `!hirenstop`
- `!shield on|off`
- Persistent roll statistics
- Persistent Hiradian Coins foundation

### Fun commands

- `!coinflip`
- `!dice`, `!dice 20`, `!dice 2d6`
- `!8ball`
- `!roll`
- `!rollstats`
- `!hug [@user]`
- `!bonk [@user]`
- `!slap [@user]`
- `!lurk`
- `!unlurk`
- `!rich`
- `!dadjoke`
- `!points`
- `!duel @user` / `!accept` / `!duelstats`
- `!trivia` / `!answer`
- `!leaderboard`
- `!raffle start|draw|close|status` / `!join`
- `!clip`
- `!break <minutes>`
- `!adtime <seconds>`

## Architecture

```text
Twitch EventSub WebSocket
          |
          v
+-----------------------+
|   EventSub Client     |
+-----------+-----------+
            |
     +------+------+
     |             |
     v             v
Commands       Moderation Engine
     |             |
     |             v
     |       Action Executor
     |          /   |   \
     |         /    |    \
     v        v     v     v
Twitch Chat  Delete Ban  Timeout
                  |
             SQLite Audit
                  |
             Discord Alert
```

## Requirements

- Ubuntu 22.04+ or another modern Linux distribution
- Python 3.12+
- A Twitch developer application
- A Twitch account for HiradianBot
- HiradianBot made a moderator in the protected channel
- User OAuth token with the required scopes
- Optional Discord webhook URL

## Quick installation

```bash
sudo apt update
sudo apt install -y python3.12 python3.12-venv git

git clone <YOUR_REPOSITORY_URL> HiradianBot
cd HiradianBot

python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e .

cp .env.example .env
nano .env

hiradianbot
```

## Environment configuration

Copy `.env.example` to `.env` and populate these values:

```dotenv
TWITCH_CLIENT_ID=
TWITCH_CLIENT_SECRET=
TWITCH_BOT_USER_ID=
TWITCH_BROADCASTER_USER_ID=
TWITCH_MODERATOR_USER_ID=
TWITCH_ACCESS_TOKEN=
TWITCH_REFRESH_TOKEN=
DISCORD_WEBHOOK_URL=
```

### Important identity rule

The OAuth token must belong to the identity represented by `TWITCH_MODERATOR_USER_ID` for moderation actions, while chat sending is performed as `TWITCH_BOT_USER_ID`. For the simplest initial deployment, make the bot account the moderator identity and keep these two IDs the same.

## Twitch OAuth scopes

The exact scopes used should match the enabled modules. A practical starting set is:

```text
user:read:chat
user:write:chat
user:bot
channel:bot
moderator:read:followers
moderator:manage:banned_users
moderator:manage:chat_messages
moderator:manage:shield_mode
moderator:read:suspicious_users
moderator:manage:warnings
clips:edit
```

Some features may require broadcaster-side authorization depending on the Twitch API route and identity configuration. Review Twitch's current scope documentation before production deployment.

## Make the bot a moderator

In the broadcaster's Twitch chat:

```text
/mod HiradianBot
```

Then verify the account appears in the moderator list.

## Start and stop monitoring

Only moderators or the broadcaster can use:

```text
!hirenstart
!hirenstop
```

`!hirenstop` pauses automated moderation detection. It deliberately does **not** disconnect the bot, so `!hirenstart` can still be received.

## Shield Mode

Moderators or the broadcaster can use:

```text
!shield on
!shield off
```

The follow-burst detector can also activate Shield Mode automatically when its threshold is exceeded.

## Security scoring

The moderation engine uses additive findings rather than a single blacklist check.

Example:

```text
Known scam phrase         +45
Unknown external domain   +20
Attack mode active        +20
                         ----
Total                      85
Result                     BAN
```

Default action thresholds:

```text
0-19   no action
20-39  alert/log
40-59  delete
60-84  timeout
85+    ban
```

All thresholds are configurable in `.env`.

## Observation mode recommendation

For the first real deployment, set the automatic action thresholds high and review `incidents` in SQLite. Tune rules from actual chat patterns before allowing aggressive automatic bans.

A safe initial approach:

```dotenv
DELETE_SCORE=60
TIMEOUT_SCORE=80
BAN_SCORE=100
```

After validating false positives, tighten the thresholds gradually.

## Database

Default path:

```text
data/hiradianbot.sqlite3
```

Main tables:

- `settings`
- `incidents`
- `command_usage`
- `user_stats`
- `known_domains`
- `known_bots`

Inspect recent incidents:

```bash
python -m sqlite3 data/hiradianbot.sqlite3 \
  "SELECT created_at,user_login,score,action,reason FROM incidents ORDER BY id DESC LIMIT 20;"
```

## Discord alerts

Discord is optional. Set:

```dotenv
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
DISCORD_ALERTS_ENABLED=true
```

Alerts currently cover moderation incidents, follow-burst attack mode, and Twitch suspicious-user signals.

## systemd deployment

Edit `deploy/hiradianbot.service` if your username or installation path differs.

Then:

```bash
sudo cp deploy/hiradianbot.service /etc/systemd/system/hiradianbot.service
sudo systemctl daemon-reload
sudo systemctl enable --now hiradianbot
sudo systemctl status hiradianbot
```

View logs:

```bash
journalctl -u hiradianbot -f
```

Restart after updating:

```bash
sudo systemctl restart hiradianbot
```

## Development

Install dev dependencies:

```bash
pip install -e '.[dev]'
```

Run tests:

```bash
pytest -q
```

Run static checks:

```bash
ruff check .
```

## Current limitations

This first version intentionally does not pretend to have the global reputation network or proprietary threat intelligence of large multi-channel moderation services.

Current gaps to address before calling it feature-complete:

- OAuth browser bootstrap utility
- Automatic persistence of refreshed Twitch tokens
- External reputation feeds for known bot accounts/domains
- Fuzzy similarity detection beyond exact normalized-message matching
- Per-channel web dashboard
- Larger configurable trivia question packs
- Persistent raffle history and eligibility rules
- Duel challenge expiry and wager support
- Quote system
- Clip confirmation/status polling
- Configurable per-command access levels
- Per-user and per-command cooldown policies
- Moderator review/appeal workflow
- Integration tests against Twitch's live APIs

The codebase is structured so these can be added as modules rather than rewrites.

## Legal documents

- [Terms of Service](TERMS_OF_SERVICE.md)
- [Privacy Policy](PRIVACY_POLICY.md)

## Disclaimer

HiradianBot is a moderation aid, not a substitute for human moderators. Automated moderation can produce false positives and should be tuned and reviewed by channel staff.

## License

MIT License. See `LICENSE`.

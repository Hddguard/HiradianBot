# HiradianBot Security Model

## Goals

HiradianBot aims to reduce moderator response time for common automated abuse patterns while keeping decisions understandable and auditable.

The system is deliberately rule-based in v0.1. Every action is tied to explicit findings and a numeric score.

## Threats covered

- common follower/viewer promotion scams;
- suspicious external links;
- repeated identical spam;
- coordinated identical messages from multiple accounts;
- excessive symbol/ASCII spam;
- rapid bursts of follow events;
- Twitch-provided suspicious-user signals;
- malicious activity while the stream is offline, using optional Shield Mode behaviour.

## Threats not fully covered yet

- sophisticated paraphrased spam campaigns;
- image-based abuse;
- obfuscated URLs using advanced Unicode tricks;
- compromised trusted accounts;
- distributed attacks with unique messages per account;
- high-quality reputation intelligence across many Twitch channels;
- semantic hate-speech classification;
- account-age scoring unless additional profile lookups are added.

## Trust boundaries

### Twitch

Twitch is the authoritative source for EventSub events and the destination for moderation actions.

### Discord

Discord is optional and receives incident summaries only when configured.

### Local database

The SQLite database contains moderation history and community statistics. Filesystem access to the database should be limited to the bot service account and administrators.

### Environment secrets

`.env` contains sensitive credentials. It must not be committed to source control.

## Action thresholds

Default:

- 20: alert/log
- 40: delete
- 60: timeout
- 85: ban

These values are configuration, not universal truths. Tune them against real channel traffic.

## Recommended rollout

1. Start in observation-oriented settings.
2. Review incidents for false positives.
3. Add trusted domains.
4. Add confirmed malicious domains.
5. Tune repeated-message limits.
6. Enable automatic delete.
7. Enable automatic timeout.
8. Enable automatic ban only after sufficient validation.

## Incident review

Every actionable decision records:

- user ID;
- username;
- message ID;
- message text;
- score;
- selected action;
- human-readable reasons;
- timestamp.

This should support later review and tuning.

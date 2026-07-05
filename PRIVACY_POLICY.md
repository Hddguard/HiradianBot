# HiradianBot Privacy Policy

**Effective date: 5 July 2026**

This Privacy Policy explains how HiradianBot may process information when used as a Twitch moderation, safety, utility, and community-interaction bot.

This policy is a starting template for a privately operated bot. The operator should replace bracketed contact details, set concrete retention periods, document the actual deployment configuration, and obtain legal review before offering HiradianBot as a public multi-user service.

## 1. Who controls the data

For a private self-hosted deployment, the person or organization operating the HiradianBot instance generally controls the local bot database and deployment configuration.

**Operator:** [INSERT OPERATOR NAME OR ENTITY]\
**Contact email:** [INSERT CONTACT EMAIL]

Depending on the circumstances and applicable law, the Twitch broadcaster or channel operator may also have responsibilities concerning moderation records and chat-related processing.

## 2. Information HiradianBot may process

Depending on enabled features, HiradianBot may process:

### Twitch account and channel information

- Twitch user ID;
- username/login name;
- display name;
- broadcaster/channel ID;
- moderator status;
- broadcaster status;
- VIP status;
- subscriber badge/status information included in chat events; and
- raid or follow event metadata made available through authorized Twitch APIs.

### Chat and moderation information

- chat message ID;
- chat message text;
- message timestamp;
- automated moderation score;
- moderation findings or reasons;
- moderation action taken;
- suspicious-user signals received from Twitch where authorized; and
- incident timestamps and audit records.

### Command and community feature information

- commands used;
- command timestamps;
- user IDs and usernames associated with command use;
- game or fun-command statistics;
- virtual point balances;
- roll statistics;
- duel, trivia, raffle, or similar community statistics if those modules are enabled.

### Technical configuration data

The deployment may store or use:

- Twitch OAuth tokens;
- Twitch application client credentials;
- Discord webhook URLs;
- database paths;
- moderation thresholds; and
- feature configuration values.

Secrets should be stored in environment files or a proper secret-management system and must not be committed to source control.

## 3. Why information is processed

HiradianBot may process information to:

- monitor and moderate Twitch chat;
- detect spam, scams, suspicious links, repetitive messages, or coordinated behaviour;
- detect rapid follow bursts or possible attack patterns;
- delete messages or apply warnings, timeouts, bans, or Shield Mode where configured;
- notify moderators about incidents;
- maintain an audit trail of automated moderation decisions;
- respond to bot commands;
- maintain user statistics and virtual points;
- debug faults and improve moderation rules; and
- protect the security and integrity of the Service.

## 4. Legal basis

The appropriate legal basis depends on the deployment, location, role of the operator, and applicable law.

Potential bases may include legitimate interests in community safety, moderation, fraud prevention, and service security; performance of a service requested by the channel operator; consent where required; or compliance with legal obligations.

Operators should determine and document the correct legal basis for their own deployment rather than relying solely on this template.

## 5. Where information is stored

By default, HiradianBot stores operational records in a local SQLite database on the server where the bot is hosted.

Default path:

```text
data/hiradianbot.sqlite3
```

The operator is responsible for securing the server, backups, credentials, filesystem permissions, and network access.

If Discord alerts are enabled, incident summaries are transmitted to the configured Discord webhook and are then processed according to Discord's own policies and the configuration of the destination server/channel.

## 6. Data sharing

HiradianBot does not need to sell personal data.

Information may be disclosed or transmitted to:

- Twitch, as necessary to receive events and perform authorized actions;
- Discord, when Discord webhook alerts are enabled;
- infrastructure providers hosting the server or backups;
- authorized channel moderators or administrators; or
- authorities or other parties where disclosure is required by law or necessary to protect legal rights and safety.

The exact recipients depend on the operator's deployment choices.

## 7. Data retention

The current codebase does not automatically delete incident and command records after a fixed period.

Before production deployment, the operator should define retention rules appropriate to the channel and applicable law. Example policy choices might include:

- detailed chat incident text: 30 to 90 days;
- moderation action metadata: 6 to 12 months;
- command usage logs: 30 to 90 days;
- aggregate game statistics: retained while the account remains active in the community or until deletion is requested where applicable.

These are examples, not legal requirements. The actual retention schedule should be documented and implemented by the operator.

## 8. Security

Reasonable security measures should include:

- restricting server access;
- using operating-system security updates;
- keeping Python dependencies updated;
- protecting OAuth tokens and client secrets;
- not committing `.env` files to Git;
- using least-privilege OAuth scopes;
- restricting SQLite file permissions;
- securing backups;
- rotating compromised credentials; and
- reviewing moderation and access logs.

No system can guarantee absolute security.

## 9. Automated decision-making

HiradianBot can make automated moderation decisions based on configured rules and scores.

Depending on configuration, an automated decision may result in:

- no action;
- a moderator alert;
- message deletion;
- a warning;
- a temporary timeout;
- a ban; or
- Shield Mode activation.

Because automated systems can make mistakes, operators should maintain human review and provide an appropriate moderation appeal or review route for their community.

## 10. Children's privacy

HiradianBot is intended to operate within Twitch channels and should be configured consistently with Twitch's age requirements and the laws applicable to the operator.

The Service should not knowingly be used to collect information from children in violation of applicable law.

## 11. User rights

Depending on applicable law, individuals may have rights concerning their personal information, such as rights to access, correction, deletion, restriction, objection, or data portability.

Requests should be directed to the operator contact listed above. The operator may need to verify identity and may retain information where legally permitted or required, including records necessary for security, abuse prevention, or legal claims.

## 12. International transfers

Twitch, Discord, hosting providers, and other infrastructure services may process information in countries other than the user's own.

The operator is responsible for assessing and documenting international transfer requirements that apply to the chosen deployment and service providers.

## 13. Changes to this Privacy Policy

This Privacy Policy may be updated as HiradianBot changes. The effective date should be revised when material changes are made.

## 14. Contact

Privacy questions or requests may be sent to:

**Operator:** [INSERT OPERATOR NAME OR ENTITY]\
**Email:** [INSERT CONTACT EMAIL]

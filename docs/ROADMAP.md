# HiradianBot Roadmap

## v0.1 - Foundation

Included in this build:

- EventSub WebSocket client
- chat monitoring
- follow burst detection
- raid welcome
- suspicious-user event hook
- stream online/offline hooks
- moderation scoring
- delete/timeout/ban action executor
- Shield Mode integration
- Discord alerts
- SQLite audit database
- initial fun commands
- persistent roll statistics
- points database foundation
- systemd unit
- README
- Terms of Service
- Privacy Policy
- tests

## v0.2 - Production hardening

- OAuth browser/bootstrap utility
- encrypted or managed secret storage option
- persistent token refresh update path
- API retry and backoff policy
- structured JSON logs
- healthcheck command/endpoint
- graceful shutdown
- retention cleanup job
- migration framework for SQLite schema changes
- configurable allow/deny domain administration commands
- configurable moderation rules

## v0.3 - Sery-style protection expansion

- external known-bot reputation ingestion
- domain reputation feeds
- fuzzy message similarity
- rolling account-cluster analysis
- first-message risk scoring
- account-age scoring
- attack-mode decay and automatic recovery
- legitimate raid grace windows
- manual incident review state
- moderator override and false-positive marking

## v0.4 - Community systems

- duel invitations and persistent duel stats
- trivia engine and question packs
- leaderboard
- raffles
- quotes
- heists/adventures
- slots using Hiradian Coins
- configurable command access levels
- per-user cooldowns
- custom aliases
- chat personality responses

## v0.5 - Stream utilities

- clip command with status polling and final clip URL
- shoutout command
- raid history
- ad timer
- break timer
- custom timers
- stream-session summaries

## v1.0 - Stable private deployment

- production OAuth flow
- tested reconnect behaviour
- migration tooling
- retention policy implementation
- moderator runbook
- backup/restore procedure
- live API integration test checklist
- documented incident response workflow

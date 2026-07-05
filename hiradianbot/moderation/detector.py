import re
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

from hiradianbot.config import Settings
from hiradianbot.models import Action, ChatMessage, Finding, ModerationDecision
from hiradianbot.moderation.normalizer import normalize_text

URL_RE = re.compile(r"(?i)\b(?:https?://|www\.)[^\s]+|\b[a-z0-9-]+\.(?:com|net|org|gg|tv|io|xyz|live|site|click)(?:/[^\s]*)?")
SCAM_PHRASES = (
    "buy followers", "buy viewers", "cheap viewers", "grow your channel",
    "best viewers", "get famous", "instant followers", "promote your channel",
    "bigfollows", "viewers for sale", "free followers",
)


class ModerationEngine:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.recent_user_messages: dict[str, deque[tuple[datetime, str]]] = defaultdict(deque)
        self.recent_global_messages: deque[tuple[datetime, str, str]] = deque()
        self.follow_events: deque[datetime] = deque()
        self.attack_mode = False
        self.allowed_domains = {"twitch.tv", "youtube.com", "youtu.be", "discord.com", "discord.gg"}
        self.denied_domains: set[str] = set()

    def _action_for_score(self, score: int) -> Action:
        if score >= self.settings.ban_score:
            return Action.BAN
        if score >= self.settings.timeout_score:
            return Action.TIMEOUT
        if score >= self.settings.delete_score:
            return Action.DELETE
        if score >= 20:
            return Action.ALERT
        return Action.NONE

    def evaluate(self, msg: ChatMessage) -> ModerationDecision:
        if msg.is_mod or msg.is_broadcaster:
            return ModerationDecision(0, Action.NONE, [])

        now = msg.timestamp
        normalized = normalize_text(msg.text)
        findings: list[Finding] = []

        for phrase in SCAM_PHRASES:
            if phrase in normalized:
                findings.append(Finding("scam_phrase", 45, f"Known scam/promotion phrase: {phrase}"))
                break

        urls = URL_RE.findall(normalized)
        for raw in urls[:3]:
            host = urlparse(raw if "://" in raw else f"https://{raw}").hostname or ""
            host = host.removeprefix("www.")
            if host in self.denied_domains:
                findings.append(Finding("deny_domain", 60, f"Denied domain: {host}"))
            elif host not in self.allowed_domains:
                findings.append(Finding("unknown_domain", 20, f"Unknown external domain: {host}"))

        if self._looks_like_ascii_spam(msg.text):
            findings.append(Finding("ascii_spam", 35, "Excessive symbol/ASCII spam"))

        user_q = self.recent_user_messages[msg.user_id]
        cutoff = now - timedelta(seconds=30)
        while user_q and user_q[0][0] < cutoff:
            user_q.popleft()
        same = sum(1 for _, text in user_q if text == normalized)
        if same >= 2:
            findings.append(Finding("repeat_spam", min(60, 20 + same * 10), "Repeated identical message spam"))
        user_q.append((now, normalized))

        global_cutoff = now - timedelta(seconds=self.settings.attack_message_window_seconds)
        while self.recent_global_messages and self.recent_global_messages[0][0] < global_cutoff:
            self.recent_global_messages.popleft()
        similar_accounts = {uid for _, uid, text in self.recent_global_messages if text == normalized and normalized}
        if len(similar_accounts) >= 3:
            findings.append(Finding("coordinated_spam", 55, "Same message posted by multiple accounts"))
        self.recent_global_messages.append((now, msg.user_id, normalized))

        if self.attack_mode:
            findings.append(Finding("attack_mode", 20, "Attack mode is active; stricter moderation applied"))

        score = min(100, sum(f.score for f in findings))
        return ModerationDecision(score, self._action_for_score(score), findings)

    def record_follow(self, when: datetime | None = None) -> bool:
        now = when or datetime.now(timezone.utc)
        cutoff = now - timedelta(seconds=self.settings.attack_follow_window_seconds)
        self.follow_events.append(now)
        while self.follow_events and self.follow_events[0] < cutoff:
            self.follow_events.popleft()
        self.attack_mode = len(self.follow_events) >= self.settings.attack_follow_count
        return self.attack_mode

    @staticmethod
    def _looks_like_ascii_spam(text: str) -> bool:
        if len(text) < 30:
            return False
        symbols = sum(1 for c in text if not c.isalnum() and not c.isspace())
        return symbols / max(1, len(text)) >= 0.55

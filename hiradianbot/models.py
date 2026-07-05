from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum


class Action(StrEnum):
    NONE = "none"
    ALERT = "alert"
    DELETE = "delete"
    WARN = "warn"
    TIMEOUT = "timeout"
    BAN = "ban"
    SHIELD = "shield"


@dataclass(slots=True)
class ChatMessage:
    message_id: str
    user_id: str
    user_login: str
    user_name: str
    text: str
    broadcaster_user_id: str
    is_mod: bool = False
    is_broadcaster: bool = False
    is_vip: bool = False
    is_subscriber: bool = False
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(slots=True)
class Finding:
    rule: str
    score: int
    reason: str


@dataclass(slots=True)
class ModerationDecision:
    score: int
    action: Action
    findings: list[Finding]

    @property
    def reason(self) -> str:
        return "; ".join(f.reason for f in self.findings) or "No suspicious behaviour detected"

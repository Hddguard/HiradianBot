from datetime import datetime, timezone
from pathlib import Path
from hiradianbot.config import Settings
from hiradianbot.models import Action, ChatMessage
from hiradianbot.moderation.detector import ModerationEngine


def settings() -> Settings:
    return Settings(
        twitch_client_id="x", twitch_bot_user_id="1", twitch_broadcaster_user_id="2",
        twitch_moderator_user_id="1", twitch_access_token="x", database_path=Path(":memory:"),
    )


def msg(text: str, user_id: str = "u1") -> ChatMessage:
    return ChatMessage("m1", user_id, user_id, user_id, text, "2", timestamp=datetime.now(timezone.utc))


def test_scam_message_is_actionable():
    engine = ModerationEngine(settings())
    decision = engine.evaluate(msg("Buy followers now at spam.xyz"))
    assert decision.score >= 60
    assert decision.action in {Action.TIMEOUT, Action.BAN}


def test_mod_messages_are_exempt():
    engine = ModerationEngine(settings())
    m = msg("buy followers spam.xyz")
    m.is_mod = True
    assert engine.evaluate(m).action == Action.NONE


def test_follow_burst_enables_attack_mode():
    s = settings()
    s.attack_follow_count = 3
    engine = ModerationEngine(s)
    assert not engine.record_follow()
    assert not engine.record_follow()
    assert engine.record_follow()

from hiradianbot.moderation.normalizer import normalize_text


def test_normalizes_leetspeak_and_unicode():
    assert normalize_text("ＢＵＹ F0LL0WERS") == "buy followers"

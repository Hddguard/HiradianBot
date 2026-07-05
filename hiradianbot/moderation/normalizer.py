import re
import unicodedata

LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "$": "s", "@": "a"})


def normalize_text(text: str) -> str:
    value = unicodedata.normalize("NFKC", text).lower().translate(LEET)
    value = re.sub(r"[\u200b-\u200f\u202a-\u202e\ufeff]", "", value)
    value = re.sub(r"(.)\1{3,}", r"\1\1\1", value)
    value = re.sub(r"[^a-z0-9:/._?&=\-\s]", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value

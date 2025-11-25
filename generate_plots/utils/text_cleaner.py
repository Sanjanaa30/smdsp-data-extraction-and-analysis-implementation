# utils/text_cleaner.py

import re


def clean_text(text: str) -> str:
    """Light cleaning: strip and collapse whitespace."""
    if not text:
        return ""
    t = text.strip()
    t = re.sub(r"\s+", " ", t)
    return t

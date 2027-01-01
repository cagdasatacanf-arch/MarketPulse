"""Whole-word keyword matching shared by the classifiers."""

import re
from functools import lru_cache

# Endings a keyword may take and still count as the same word. Anything else is
# a different word: "AI" must not match "said", nor "war" match "software".
PLURAL_ENDINGS = "s|es"
INFLECTED_ENDINGS = "s|es|d|ed|ing|al|ance|ation|ure|ures"


@lru_cache(maxsize=4096)
def _pattern(keyword: str, endings: str) -> re.Pattern[str]:
    return re.compile(rf"(?<!\w){re.escape(keyword)}(?:{endings})?(?!\w)", re.IGNORECASE)


def contains_keyword(text: str, keyword: str, endings: str = PLURAL_ENDINGS) -> bool:
    """Whether text contains keyword as a word or phrase, ignoring case."""
    keyword = keyword.strip()
    return bool(keyword) and _pattern(keyword, endings).search(text) is not None

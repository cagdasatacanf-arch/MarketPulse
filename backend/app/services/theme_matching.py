"""Match articles against user-defined investment themes."""

from app.services.text_matching import contains_keyword


def match_themes(text: str, active_themes: list[dict]) -> list[str]:
    """Match text against active themes and return matching theme names."""
    matched = []

    for theme in active_themes:
        keywords = theme.get("keywords", [])
        for keyword in keywords:
            if contains_keyword(text, keyword):
                matched.append(theme["name"])
                break

    return matched

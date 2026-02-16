"""Match articles against user-defined investment themes."""


def match_themes(text: str, active_themes: list[dict]) -> list[str]:
    """Match text against active themes and return matching theme names."""
    matched = []
    text_lower = text.lower()

    for theme in active_themes:
        keywords = theme.get("keywords", [])
        for keyword in keywords:
            if keyword.lower() in text_lower:
                matched.append(theme["name"])
                break

    return matched

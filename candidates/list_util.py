def dedupe(items: list) -> list:
    """Remove duplicates from a list, keeping the first occurrence's order."""
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result

"""Find missing wardrobe basics by category."""
BASICS = {
    "tops": ["white shirt", "navy blazer", "crew sweater"],
    "bottoms": ["charcoal trousers", "dark jeans", "khaki chinos"],
    "footwear": ["black oxfords", "white sneakers", "loafers"],
    "outerwear": ["wool coat", "rain jacket"],
}
def _norm(items):
    return {str(i).strip().lower() for i in items}
def find_gaps(owned):
    """owned: iterable of item names owned. Return {category: [missing,...]} sorted, omitting complete categories."""
    have = _norm(owned)
    gaps = {}
    for category, basics in BASICS.items():
        missing = sorted(b for b in basics if b.lower() not in have)
        if missing:
            gaps[category] = missing
    return gaps
def completeness(owned):
    """Return fraction (0.0-1.0) of all basics owned."""
    have = _norm(owned)
    total = sum(len(v) for v in BASICS.values())
    owned_count = sum(1 for basics in BASICS.values() for b in basics if b.lower() in have)
    return round(owned_count / total, 4) if total else 1.0
def next_purchase(owned):
    """Return the first missing basic in category order, or None when complete."""
    gaps = find_gaps(owned)
    for category in BASICS:
        if category in gaps:
            return gaps[category][0]
    return None

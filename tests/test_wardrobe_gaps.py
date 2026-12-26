import sys; sys.path.insert(0, "tools")
from wardrobe_gaps import find_gaps, completeness, next_purchase, BASICS
def test_find_gaps():
    gaps = find_gaps(["white shirt", "dark jeans"])
    assert gaps["tops"] == ["crew sweater", "navy blazer"]
    assert gaps["bottoms"] == ["charcoal trousers", "khaki chinos"]
    assert "footwear" in gaps
def test_complete_wardrobe_has_no_gaps():
    all_items = [b for v in BASICS.values() for b in v]
    assert find_gaps(all_items) == {}
    assert completeness(all_items) == 1.0
    assert next_purchase(all_items) is None
def test_completeness_and_case_insensitive():
    assert completeness([]) == 0.0
    assert completeness(["WHITE SHIRT"]) == round(1/11, 4)
    assert next_purchase([]) == "crew sweater"

"""Tests for truthful resume tailoring guardrails."""
from tools.truthful_tailor_check import check_tailored_bullet, redact_resume_pii


def test_flags_invented_metrics():
    orig = "Built automated data extraction pipelines and improved query performance."
    tail = "Built automated data extraction pipelines, boosting query speed by 45% and saving $20K."
    result = check_tailored_bullet(orig, tail)
    assert result["safe"] is False
    assert "45%" in result["new_metrics"]
    assert "$20k" in result["new_metrics"]
    assert result["pii_found"] == []


def test_allows_rephrasing_with_existing_metrics():
    orig = "Delivered 6+ on-time releases and cut navigation steps by 40%."
    tail = "Shipped 6+ scheduled releases while reducing user navigation steps by 40%."
    result = check_tailored_bullet(orig, tail)
    assert result["safe"] is True
    assert result["new_metrics"] == []
    assert result["warnings"] == []


def test_flags_and_redacts_pii():
    orig = "Led customer onboarding."
    tail = "Led customer onboarding; contact jane@example.com or 212-555-0144 (SSN 123-45-6789)."
    result = check_tailored_bullet(orig, tail)
    assert result["safe"] is False
    assert result["pii_found"] == ["email", "phone", "ssn"]

    redacted = redact_resume_pii(tail)
    assert "[EMAIL]" in redacted
    assert "[PHONE]" in redacted
    assert "[SSN]" in redacted
    assert "jane@example.com" not in redacted

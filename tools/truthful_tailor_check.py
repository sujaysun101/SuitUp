"""Deterministic truthfulness and privacy guardrails for tailored resume edits."""
import re

NUMBER_RE = re.compile(
    r"(?:\$\d{1,3}(?:,\d{3})*(?:\.\d+)?[KMBkmb]?|\b\d+(?:\.\d+)?%|\b\d+(?:\.\d+)?x\b|\b\d{1,3}(?:,\d{3})+\b|\b\d+(?:\.\d+)?\+?)"
)
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?<!\w)(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}(?!\w)")
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def extract_metrics(text):
    """Extract normalized numeric tokens (percentages, currencies, multipliers, counts)."""
    raw = text or ""
    return {m.strip().lower().replace(",", "") for m in NUMBER_RE.findall(raw)}


def check_tailored_bullet(original, tailored):
    """Flag numeric claims added in `tailored` that did not appear in `original`.

    Also detects raw PII patterns (email, phone, SSN) accidentally inserted into bullets.
    """
    orig_metrics = extract_metrics(original)
    tail_metrics = extract_metrics(tailored)
    new_metrics = sorted(tail_metrics - orig_metrics)

    pii_found = []
    tail_text = tailored or ""
    if EMAIL_RE.search(tail_text):
        pii_found.append("email")
    if PHONE_RE.search(tail_text):
        pii_found.append("phone")
    if SSN_RE.search(tail_text):
        pii_found.append("ssn")

    warnings = []
    if new_metrics:
        warnings.append(f"Unverified numeric claims added: {', '.join(new_metrics)}")
    if pii_found:
        warnings.append(f"Potential PII detected in bullet: {', '.join(pii_found)}")

    return {
        "safe": not new_metrics and not pii_found,
        "new_metrics": new_metrics,
        "pii_found": pii_found,
        "warnings": warnings,
    }


def redact_resume_pii(text):
    """Redact emails, phone numbers, and SSNs from resume text before sharing."""
    out = text or ""
    out = EMAIL_RE.sub("[EMAIL]", out)
    out = SSN_RE.sub("[SSN]", out)
    out = PHONE_RE.sub("[PHONE]", out)
    return out

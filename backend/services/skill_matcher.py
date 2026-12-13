"""Deterministic boundary-aware skill matching. Pure stdlib."""
import re
def _pattern(skill):
    return re.compile(r"(?<![A-Za-z0-9])"+re.escape(skill.lower())+r"(?![A-Za-z0-9])")
def match_skills(text,skills):
    lowered=(text or "").lower()
    return sorted({s for s in skills if _pattern(s).search(lowered)})
def coverage(text,skills):
    if not skills: return 0.0
    return len(match_skills(text,skills))/len(set(skills))

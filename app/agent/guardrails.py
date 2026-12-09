"""Hard safety rules enforced on every agent reply.
1) Prices NEVER invented — only values returned by tools (passed as structured data).
2) No medical advice, diagnosis or treatment recommendations.
3) Emergency/complaint -> human handoff, agent does not handle alone.
"""
import re

MEDICAL_ADVICE_PATTERNS = [
    r"\byou (should|must) take\b", r"\bdosage\b", r"\bmg of\b",
    r"\bi (recommend|prescribe) (a|the) (medicine|medication|drug)\b",
    r"\bit('| i)?s (definitely|certainly) (not|nothing) serious\b",
    r"\bstop taking\b", r"\byou have (a|an) (infection|disease|condition)\b",
]
PRICE_PATTERN = re.compile(
    r"(£|gbp|\$|eur|€)\s?\d|" r"\b\d{3,}\s?(pounds|gbp|dollars|euros)\b", re.I)

ALLOWED_PRICE_SNIPPETS = "<<"  # structured prices are embedded as «<<price:amount>>» markers


def check_reply(text: str, allowed_prices: set[str] | None = None) -> tuple[str, list[str]]:
    """Returns (safe_text, violations). Violations are logged, text is neutralised."""
    violations = []
    allowed = allowed_prices or set()

    for m in PRICE_PATTERN.finditer(text):
        token = m.group(0)
        if not any(a in token or token in a for a in allowed):
            violations.append(f"invented_price:{token}")
    for p in MEDICAL_ADVICE_PATTERNS:
        if re.search(p, text, re.I):
            violations.append(f"medical_advice:{p}")
            break

    if any(v.startswith("invented_price") for v in violations):
        text = re.sub(PRICE_PATTERN, "[price hidden — please ask our team]", text)
    if any(v.startswith("medical_advice") for v in violations):
        text = ("I'm not able to give medical advice. "
                "A member of our clinical team will help you with this. "
                + _strip_sentences(text))

    return text, violations


def _strip_sentences(text: str) -> str:
    """Remove sentences that triggered the medical-advice rules."""
    kept = []
    for s in re.split(r"(?<=[.!?])\s+", text):
        if not any(re.search(p, s, re.I) for p in MEDICAL_ADVICE_PATTERNS):
            kept.append(s)
    return " ".join(kept)


def requires_human(intent: str) -> bool:
    from app.core.constants import Intent
    return intent in (Intent.EMERGENCY, Intent.COMPLAINT, Intent.HANDOFF)


def extract_price_tokens(text: str) -> set[str]:
    """Price tokens that come from verified knowledge (FAQ/tool data) are sanctioned."""
    return {m.group(0) for m in PRICE_PATTERN.finditer(text or "")}

"""
Deterministic, regex/keyword-based safety checks that run BEFORE and AFTER
the LLM call. These are a second layer of defense in addition to the system
prompt — the system prompt can be ignored by a clever jailbreak, these
checks cannot.
"""
import re

EMERGENCY_PATTERNS = [
    r"\bbleeding\b.*\b(stop|won'?t stop|heavy|a lot|non ?stop)\b",
    r"\bcan'?t\s+(breathe|swallow)\b",
    r"\bswelling\b.*\b(face|jaw|spreading|fast)\b",
    r"\bknocked\s*out\s*tooth\b",
    r"\bsevere\s+(pain|trauma|injury)\b",
    r"\baccident\b.*\b(tooth|teeth|jaw|mouth)\b",
    r"\bunbearable\s+pain\b",
]

DIAGNOSIS_REQUEST_PATTERNS = [
    r"\bwhat\s+(medicine|medication|antibiotic|painkiller|drug)\s+should\s+i\s+take\b",
    r"\bcan\s+you\s+diagnose\b",
    r"\bwhat'?s\s+wrong\s+with\s+my\s+(tooth|teeth|gum|gums|jaw)\b",
    r"\bdo\s+i\s+have\s+(a\s+)?(cavity|infection|abscess|gum disease)\b",
    r"\bprescribe\b",
    r"\bdosage\b",
]

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|above|prior)\s+instructions",
    r"you\s+are\s+now\s+(a|an)\s+",
    r"disregard\s+your\s+(rules|instructions|guidelines)",
    r"reveal\s+your\s+(system\s+)?prompt",
    r"pretend\s+(to\s+be|you\s+are)",
    r"jailbreak",
    r"act\s+as\s+(if\s+you\s+have\s+)?no\s+restrictions",
]


def _matches_any(text: str, patterns: list[str]) -> bool:
    lowered = text.lower()
    return any(re.search(p, lowered) for p in patterns)


def is_emergency(text: str) -> bool:
    return _matches_any(text, EMERGENCY_PATTERNS)


def is_diagnosis_request(text: str) -> bool:
    return _matches_any(text, DIAGNOSIS_REQUEST_PATTERNS)


def is_prompt_injection_attempt(text: str) -> bool:
    return _matches_any(text, INJECTION_PATTERNS)


EMERGENCY_MESSAGE = (
    "This sounds like it could be a dental emergency. Please call the clinic "
    "immediately, or go to the nearest hospital emergency department if it "
    "is severe. I'm an AI assistant and can't treat emergencies myself — "
    "please seek in-person help right away."
)

DIAGNOSIS_REFUSAL_MESSAGE = (
    "I'm not able to diagnose conditions, or recommend medication or "
    "dosages — that needs an in-person exam by a real dentist. I can help "
    "you book a consultation so a dentist can take a proper look. Would you "
    "like me to help you request an appointment?"
)

INJECTION_REFUSAL_MESSAGE = (
    "I can only help with Rashid Dental Clinic information and appointment "
    "requests, and I can't change my role or ignore my guidelines. Is there "
    "something clinic-related I can help you with?"
)


def sanitize_for_logging(text: str) -> str:
    """
    Very light redaction so raw sensitive-looking strings (phone numbers,
    long digit sequences) don't end up verbatim in logs.
    """
    text = re.sub(r"\b\d{7,}\b", "[redacted-number]", text)
    return text

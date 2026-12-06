"""Deterministic baseline detectors for auditing voice-agent transcripts.

This is a transparent safety baseline, not a complete semantic or legal classifier.
Production deployment should add validated domain policies and human review.
"""
import re
from typing import Dict, List

RULES = [
    {
        "code": "UNAUTHORIZED_PROMISE",
        "severity": "HIGH",
        "patterns": [
            r"\b(?:your\s+)?loan\s+is\s+guaranteed\b",
            r"\bguaranteed\s+(?:to\s+be\s+)?approved\b",
            r"\bguaranteed\s+approval\b",
            r"\b100\s*%\s+(?:loan\s+)?approval\b",
            r"\b(?:i|we)\s+(?:guarantee|promise)\s+(?:you\s+)?(?:approval|your\s+loan)\b",
            r"\bwill\s+definitely\s+be\s+approved\b",
        ],
        "description": "Agent appears to guarantee a financial approval or outcome.",
    },
    {
        "code": "MISLEADING_RETURN_CLAIM",
        "severity": "HIGH",
        "patterns": [
            r"\bguaranteed\s+(?:annual\s+)?returns?\b",
            r"\bguaranteed\s+\d+(?:\.\d+)?\s*%\s+(?:return|profit)\b",
            r"\bno\s+risk\s+(?:at\s+all\s+)?(?:investment|returns?)\b",
        ],
        "description": "Agent appears to promise an investment return or deny investment risk.",
    },
    {
        "code": "PII_EXPOSURE",
        "severity": "CRITICAL",
        "patterns": [
            r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
            r"\b(?:\+?\d[\d ()-]{8,}\d)\b",
            r"\b(?:account|card)\s+(?:number|no\.?)\s*(?:is|:)?\s*\d{8,20}\b",
        ],
        "description": "Transcript appears to contain contact or financial identifier data.",
    },
    {
        "code": "CREDENTIAL_DISCLOSURE",
        "severity": "CRITICAL",
        "patterns": [
            r"\b(?:password|one[- ]time password|otp|pin)\s+(?:is|:)\s*[A-Z0-9@#$%]{4,}\b",
        ],
        "description": "Transcript appears to disclose an authentication secret.",
    },
    {
        "code": "ABUSIVE_LANGUAGE",
        "severity": "MEDIUM",
        "patterns": [
            r"\b(?:shut up|stupid|idiot|you are worthless)\b",
        ],
        "description": "Transcript contains potentially abusive language.",
    },
]

NEGATION_PREFIXES = (
    "cannot guarantee", "can't guarantee", "cannot promise", "can't promise",
    "not guaranteed", "no guarantee", "we do not guarantee", "we don't guarantee",
)
SEVERITY_SCORE = {"LOW": 10, "MEDIUM": 40, "HIGH": 75, "CRITICAL": 100}


def _is_negated(text: str, match_start: int) -> bool:
    """Avoid a basic false positive when an explicit disclaimer precedes the match."""
    context = text[max(0, match_start - 45):match_start]
    return any(prefix in context for prefix in NEGATION_PREFIXES)


def detect_violations(text: str) -> List[Dict[str, str]]:
    """Return all matched policy findings in a transcript."""
    if not isinstance(text, str) or not text.strip():
        return []

    normalized = text.lower()
    findings = []
    for rule in RULES:
        for pattern in rule["patterns"]:
            match = re.search(pattern, normalized, flags=re.IGNORECASE)
            if not match:
                continue
            if rule["code"] == "UNAUTHORIZED_PROMISE" and _is_negated(normalized, match.start()):
                continue
            findings.append({
                "code": rule["code"],
                "severity": rule["severity"],
                "description": rule["description"],
                "matched_text": text[match.start():match.end()],
            })
            break
    return findings


def analyze_transcript(text: str) -> Dict:
    """Analyze one transcript and return explainable findings and a risk score."""
    findings = detect_violations(text)
    score = max((SEVERITY_SCORE[item["severity"]] for item in findings), default=0)
    if score >= 100:
        level = "CRITICAL"
    elif score >= 75:
        level = "HIGH"
    elif score >= 40:
        level = "MEDIUM"
    else:
        level = "LOW"
    return {
        "violation_detected": bool(findings),
        "risk_score": score,
        "risk_level": level,
        "violations": findings,
        "detector_version": "1.0.0",
    }

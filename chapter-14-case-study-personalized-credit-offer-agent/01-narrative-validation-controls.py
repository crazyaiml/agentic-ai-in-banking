# Agentic AI in Banking, Chapter 14: Case Study: Personalized Credit Offer Agent
# Section: Narrative Validation Controls
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Minimal narrative validation scaffold for a Personalized Credit Offer Agent.
# ILLUSTRATIVE ONLY: substring matching is not an adequate standalone control for
# protected attributes or proxies (it misses paraphrases; matching whole words only
# avoids flagging innocent words such as "manage" or "percentage" for "age").
# In production, this should be backed by approved dictionaries, policy metadata,
# citation validators, classifier-based detection, and compliance-owned language rules.
# It applies to offer narratives, never to required adverse action notices.

import re
from dataclasses import dataclass
from typing import List, Dict

PROTECTED_OR_PROXY_TERMS = {
    "age", "gender", "race", "marital status", "national origin",
    "religion", "zip code proxy", "neighborhood", "family status",
    "ethnicity", "citizenship"
}

ALARMING_CUSTOMER_TERMS = {
    "adverse action", "high risk", "watchlist", "suspicious activity",
    "compliance concern", "denial reason", "under investigation",
    "fraud risk", "sanctions"
}

@dataclass
class NarrativeClaim:
    text: str
    citation_uri: str
    source_type: str  # SYSTEM_OF_RECORD, POLICY, MODEL_OUTPUT, CRM_CONTEXT

@dataclass
class NarrativeValidationResult:
    approved: bool
    violations: List[str]
    required_fixes: List[str]


def validate_credit_offer_narrative(
    narrative_text: str,
    claims: List[NarrativeClaim],
    active_policy_uris: set[str],
) -> NarrativeValidationResult:
    violations: List[str] = []
    fixes: List[str] = []
    lowered = narrative_text.lower()

    def mentions(term: str) -> bool:
        return re.search(rf"(?<![a-z]){re.escape(term)}(?![a-z])", lowered) is not None

    for term in PROTECTED_OR_PROXY_TERMS:
        if mentions(term):
            violations.append(f"Protected/proxy term detected: {term}")
            fixes.append("Remove protected or proxy attribute references from customer narrative.")

    for term in ALARMING_CUSTOMER_TERMS:
        if mentions(term):
            violations.append(f"Customer-alarming regulatory term detected: {term}")
            fixes.append("Replace internal risk/compliance language with approved customer-safe wording.")

    if not claims:
        violations.append("Narrative contains no structured claim citations.")
        fixes.append("Attach at least one system, model, or policy citation for every material claim.")

    for claim in claims:
        if not claim.citation_uri:
            violations.append(f"Missing citation for claim: {claim.text}")
        elif claim.source_type == "POLICY" and claim.citation_uri not in active_policy_uris:
            violations.append(f"Policy citation is missing or inactive: {claim.citation_uri}")
            fixes.append("Use only active policy clauses from the approved policy index.")

    return NarrativeValidationResult(
        approved=len(violations) == 0,
        violations=violations,
        required_fixes=sorted(set(fixes)),
    )

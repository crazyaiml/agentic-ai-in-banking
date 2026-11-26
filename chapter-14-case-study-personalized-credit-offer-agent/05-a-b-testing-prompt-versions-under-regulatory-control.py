# Agentic AI in Banking, Chapter 14: Case Study: Personalized Credit Offer Agent
# Section: A/B Testing Prompt Versions Under Regulatory Control
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

import hashlib

APPROVED_PROMPT_VARIANTS = {
    "A": "pcoa_prompt_concise_v1.0.0",
    "B": "pcoa_prompt_treasury_growth_v1.0.0",
    "C": "pcoa_prompt_cashflow_stability_v1.0.0",
}


def assign_prompt_variant(customer_id: str, experiment_id: str) -> str:
    # Deterministic assignment enables auditability and avoids runtime randomness.
    digest = hashlib.sha256(f"{experiment_id}:{customer_id}".encode("utf-8")).hexdigest()
    bucket = int(digest[:8], 16) % len(APPROVED_PROMPT_VARIANTS)
    return list(APPROVED_PROMPT_VARIANTS.keys())[bucket]


def validate_experiment_scope(customer_profile: dict) -> bool:
    # Experiment eligibility should be based on approved operational criteria,
    # not protected attributes or proxies.
    return (
        customer_profile.get("consent_for_marketing") is True
        and customer_profile.get("risk_tier") in {"TIER_A", "TIER_B"}
        and customer_profile.get("active_complaint") is False
    )

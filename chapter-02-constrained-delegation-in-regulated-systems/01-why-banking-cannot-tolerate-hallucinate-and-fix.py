# Agentic AI in Banking, Chapter 2: Constrained Delegation in Regulated Systems
# Section: Why Banking Cannot Tolerate "Hallucinate-and-Fix"
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Schema enforcement example: reject invalid credit-offer payloads before API execution
from enum import Enum
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional

class OfferType(str, Enum):
    BALANCE_TRANSFER = "BALANCE_TRANSFER"
    CREDIT_LIMIT_INCREASE = "CREDIT_LIMIT_INCREASE"
    CASH_BACK_CARD = "CASH_BACK_CARD"

class CreditOfferIntent(BaseModel):
    customer_id: str = Field(..., min_length=8, max_length=32)
    offer_type: OfferType
    proposed_limit: float = Field(..., gt=0, le=25000)
    apr: float = Field(..., ge=0.0, le=36.0)
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    adverse_action_reason: Optional[str] = None
    protected_attribute_used: bool = False

    @field_validator("customer_id")
    @classmethod
    def customer_id_must_not_contain_pii(cls, value: str) -> str:
        # Reject obvious PII-like identifiers. Real implementations should use stronger PII detection.
        if "@" in value or "-" in value:
            raise ValueError("customer_id must be an internal opaque identifier, not email, SSN, or raw PII")
        return value

    @model_validator(mode="after")
    def enforce_policy_constraints(self):
        if self.protected_attribute_used:
            raise ValueError("Offer blocked: protected attribute was detected in decision path")

        if self.confidence_score < 0.85:
            raise ValueError("Offer blocked: confidence score below approval threshold")

        if self.offer_type == OfferType.CREDIT_LIMIT_INCREASE and self.proposed_limit > 10000:
            raise ValueError("Offer blocked: credit-limit increase exceeds autonomous delegation ceiling")

        if self.apr > 29.99 and not self.adverse_action_reason:
            raise ValueError("Offer blocked: high APR requires documented adverse-action or pricing rationale")

        return self

def submit_credit_offer(agent_payload: dict) -> str:
    try:
        validated_offer = CreditOfferIntent(**agent_payload)
        # Only validated_offer should be passed to the protected offer-management API.
        return f"APPROVED FOR API SUBMISSION: {validated_offer.customer_id} / {validated_offer.offer_type}"
    except Exception as exc:
        # Invalid payloads are rejected and escalated instead of being repaired by the agent.
        return f"REJECTED BY SCHEMA GATEWAY: {exc}. Routing to human review."

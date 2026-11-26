# Agentic AI in Banking, Chapter 2: Constrained Delegation in Regulated Systems
# Section: Implementation Spotlight: The Policy Gatekeeper Pattern
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Technical illustration of the Policy Gatekeeper Pattern separating reasoning from tool execution
from pydantic import BaseModel, Field, field_validator
from typing import Dict, Any

class FeeWaiverIntent(BaseModel):
    customer_id: str
    waiver_amount: float = Field(..., description="The USD amount of the fee to waive.")
    reason_code: str

    @field_validator("waiver_amount")
    @classmethod
    def enforce_hard_ceiling(cls, value: float) -> float:
        # A deterministic guardrail embedded directly into the structural type definition
        HARD_CEILING = 150.00
        if value > HARD_CEILING:
            raise ValueError(f"Waiver request of ${value} exceeds strict corporate delegation ceiling of ${HARD_CEILING}")
        return value

def execute_agent_action(agent_intent: Dict[str, Any]) -> str:
    try:
        # Step 1: Intercept the stochastic JSON output and force it through the deterministic gatekeeper
        validated_intent = FeeWaiverIntent(**agent_intent)
        
        # Step 2: Intent has passed structural and policy validation. Proceed to call protected core ledger API.
        return f"SUCCESS: Waived ${validated_intent.waiver_amount} for customer {validated_intent.customer_id}."
        
    except Exception as e:
        # Step 3: Circuit breaker tripped. Force transition to Tier 4: Escalate.
        return f"CIRCUIT BREAKER TRIPPED: Action rejected due to policy violation: {str(e)}. Routing to human supervisor."

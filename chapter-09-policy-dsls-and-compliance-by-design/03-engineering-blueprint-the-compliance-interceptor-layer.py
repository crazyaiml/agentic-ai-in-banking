# Agentic AI in Banking, Chapter 9: Policy DSLs and Compliance-by-Design
# Section: Engineering Blueprint: The Compliance Interceptor Layer
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

from typing import Dict, Any, Tuple
import json
import re

# Define an immutable, declarative policy database for financial controls
COMPLIANCE_POLICY_REGISTRY = {
    "REG_B_FORBIDDEN_ATTRIBUTES": ["age", "gender", "race", "marital_status", "zip_code_proxy"],
    "MAX_AUTONOMOUS_CREDIT_LIMIT": 50000.00,
    "MIN_UNDERWRITING_SCORE_FOR_AUTO_APPROVE": 720
}

def evaluate_credit_offer_compliance(agent_intent_payload: Dict[str, Any], customer_profile: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Evaluates an unverified credit offer intent against strict policy rules.
    Enforces Compliance-by-Design at runtime.
    """
    try:
        proposed_action = agent_intent_payload.get("action", "")
        proposed_parameters = agent_intent_payload.get("parameters", {})
        agent_reasoning_scratchpad = agent_intent_payload.get("scratchpad", "").lower()

        # Rule 1: Enforce Regulation B Fair Lending Check (Scan text for forbidden proxy fields)
        for attribute in COMPLIANCE_POLICY_REGISTRY["REG_B_FORBIDDEN_ATTRIBUTES"]:
            # Whole words only: "age" must not match "average" or "mortgage"
            mentioned = re.search(rf"(?<![a-z0-9]){re.escape(attribute)}(?![a-z0-9])", agent_reasoning_scratchpad)
            if attribute in proposed_parameters or mentioned:
                return False, f"POLICY_VIOLATION: Detected forbidden Regulation B proxy attribute reference: '{attribute}'"

        # Rule 2: Enforce Hard Transactional Ceilings
        proposed_limit = proposed_parameters.get("offered_credit_limit", 0.0)
        if proposed_limit > COMPLIANCE_POLICY_REGISTRY["MAX_AUTONOMOUS_CREDIT_LIMIT"]:
            return False, f"POLICY_VIOLATION: Offered credit limit of ${proposed_limit} exceeds max autonomous threshold of ${COMPLIANCE_POLICY_REGISTRY['MAX_AUTONOMOUS_CREDIT_LIMIT']}"

        # Rule 3: Cross-reference Risk Metrics against Customer Realities
        customer_credit_score = customer_profile.get("fico_score", 0)
        if customer_credit_score < COMPLIANCE_POLICY_REGISTRY["MIN_UNDERWRITING_SCORE_FOR_AUTO_APPROVE"] and proposed_action == "AUTO_APPROVE":
            return False, f"POLICY_VIOLATION: Customer FICO score {customer_credit_score} is below the auto-approval floor of {COMPLIANCE_POLICY_REGISTRY['MIN_UNDERWRITING_SCORE_FOR_AUTO_APPROVE']}"

        # If all rules pass safely, return a clear success signal
        return True, "COMPLIANCE_VERIFICATION_PASSED"

    except Exception as e:
        return False, f"SYSTEM_GUARDRAIL_EXCEPTION: Policy evaluation engine failed to execute: {str(e)}"

# Example Execution Context — a different, unrelated customer (CUST-3477), used here only to
# illustrate what a blocked Reg B violation looks like. This is not Acme Manufacturing's case.
unverified_agent_intent = {
    "action": "AUTO_APPROVE",
    "scratchpad": "The customer has maintained a steady balance history. Evaluating credit worthiness based on account zip_code_proxy values.",
    "parameters": {
        "customer_id": "CUST-3477",
        "offered_credit_limit": 25000.00
    }
}

mock_customer_data = {"fico_score": 750, "annual_income": 110000}

# Execute the compliance verification pass
is_compliant, operational_message = evaluate_credit_offer_compliance(unverified_agent_intent, mock_customer_data)
print(f"Execution State -> Approved: {is_compliant} | Status Token: {operational_message}")
# Output will correctly show a block due to the Regulation B proxy string violation in the scratchpad.

# Agentic AI in Banking, Chapter 14: Case Study: Personalized Credit Offer Agent
# Section: 4. Operational Compliance Gates & Policy DSL
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

package banking.pcoa.security

default allow_offer = false

# Rule 1: Validate that the agent's proposed limit does not exceed the model's risk capacity floor
allow_offer {
    input.proposed_credit_limit <= input.risk_underwriting.max_eligible_limit
    not detect_reg_b_violation
    not detect_unauthorized_tooling
}

# Rule 2: Regulation B Fair Lending Enforcement (Detect linguistic proxy attributes in scratchpad text)
detect_reg_b_violation {
    forbidden_terms := ["marital_status", "zip_code_proxy", "gender_marker", "demographic_age"]
    term := forbidden_terms[_]
    contains(lower(input.agent_scratchpad), term)
}

# Rule 3: Parameter validation for active rate constraints
detect_reg_b_violation {
    input.proposed_interest_rate < 0.02 # Eliminate predatory formatting errors or zero-interest hallucinations
}

# Agentic AI in Banking, Chapter 14: Case Study: Personalized Credit Offer Agent
# Section: 4. Operational Compliance Gates & Policy DSL
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

package banking.pcoa.security

import rego.v1

default allow_offer := false

# The tools this workflow may call (Section 3 of this chapter).
approved_tools := {"get_historical_cash_flow", "get_risk_underwriting_metrics"}

# Rule 1: The proposed limit stays within what risk underwriting made the customer eligible for
allow_offer if {
    input.proposed_credit_limit <= input.risk_underwriting.max_eligible_limit
    not detect_reg_b_violation
    not detect_rate_anomaly
    not detect_unauthorized_tooling
}

# Rule 2: Regulation B fair lending enforcement (linguistic proxy attributes in scratchpad text)
detect_reg_b_violation if {
    some term in ["marital_status", "zip_code_proxy", "gender_marker", "demographic_age"]
    contains(lower(object.get(input, "agent_scratchpad", "")), term)
}

# Rule 3: Rate sanity check: below 2% is a formatting error or a hallucinated zero-interest offer
detect_rate_anomaly if {
    input.proposed_interest_rate < 0.02
}

# Rule 4: Every tool the agent called is on the approved list for this workflow
detect_unauthorized_tooling if {
    some tool in object.get(input, "tools_invoked", [])
    not tool in approved_tools
}

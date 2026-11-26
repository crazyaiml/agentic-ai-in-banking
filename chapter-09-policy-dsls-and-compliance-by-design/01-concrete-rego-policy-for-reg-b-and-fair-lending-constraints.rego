# Agentic AI in Banking, Chapter 9: Policy DSLs and Compliance-by-Design
# Section: Concrete Rego Policy for Reg B and Fair Lending Constraints
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

package banking.credit_offer

import rego.v1

# Default decision: deny unless all checks pass.
default allow := false

protected_attributes := {
  "age",
  "race",
  "gender",
  "marital_status",
  "national_origin",
  "religion",
  "zip_code_proxy"
}

max_autonomous_credit_limit := 50000
min_auto_approval_fico := 720

# The agent's own text. A missing field counts as empty, so leaving one out cannot skip a check.
agent_text := lower(concat(" ", [
  object.get(input.intent, "scratchpad", ""),
  object.get(input.intent, "generated_explanation", ""),
  object.get(input.intent, "recommendation_rationale", "")
]))

# Block if the agent intent explicitly includes a protected attribute.
violation contains msg if {
  some attr in protected_attributes
  attr in object.keys(object.get(input.intent, "parameters", {}))
  msg := sprintf("Protected attribute present in tool parameters: %s", [attr])
}

# Block if the agent scratchpad, explanation, or rationale references a protected attribute
# (whole words: "age" must not match "average" or "mortgage").
violation contains msg if {
  some attr in protected_attributes
  regex.match(sprintf(`(^|[^a-z0-9])%s([^a-z0-9]|$)`, [attr]), agent_text)
  msg := sprintf("Protected attribute referenced in agent text: %s", [attr])
}

# Block if proposed credit limit exceeds autonomous delegation authority.
violation contains msg if {
  input.intent.parameters.offered_credit_limit > max_autonomous_credit_limit
  msg := sprintf("Offered credit limit exceeds autonomous threshold: %v", [input.intent.parameters.offered_credit_limit])
}

# Block auto-approval when customer score is below policy floor (a missing score counts as 0).
violation contains msg if {
  input.intent.action == "AUTO_APPROVE"
  fico := object.get(object.get(input, "customer", {}), "fico_score", 0)
  fico < min_auto_approval_fico
  msg := sprintf("FICO score below auto-approval floor: %v", [fico])
}

# Require a documented evidence bundle for any customer-impacting credit action (missing = none).
violation contains msg if {
  input.intent.customer_impacting == true
  count(object.get(input.intent, "evidence_uris", [])) == 0
  msg := "Missing evidence URIs for customer-impacting credit action"
}

allow if count(violation) == 0

decision := {
  "allow": allow,
  "violations": [msg | some msg in violation],
  "policy_id": "credit_offer_reg_b_v1.0.0",
  "policy_domain": "fair_lending_reg_b"
}

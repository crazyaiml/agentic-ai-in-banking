# Agentic AI in Banking, Chapter 9: Policy DSLs and Compliance-by-Design
# Section: Concrete Rego Policy for Reg B and Fair Lending Constraints
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

package banking.credit_offer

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

# Block if the agent intent explicitly includes a protected attribute.
violation[msg] {
  attr := protected_attributes[_]
  input.intent.parameters[attr]
  msg := sprintf("Protected attribute present in tool parameters: %s", [attr])
}

# Block if the agent scratchpad, explanation, or generated narrative references a protected attribute.
violation[msg] {
  attr := protected_attributes[_]
  text := lower(concat(" ", [
    input.intent.scratchpad,
    input.intent.generated_explanation,
    input.intent.recommendation_rationale
  ]))
  contains(text, attr)
  msg := sprintf("Protected attribute referenced in agent text: %s", [attr])
}

# Block if proposed credit limit exceeds autonomous delegation authority.
violation[msg] {
  input.intent.parameters.offered_credit_limit > max_autonomous_credit_limit
  msg := sprintf("Offered credit limit exceeds autonomous threshold: %v", [input.intent.parameters.offered_credit_limit])
}

# Block auto-approval when customer score is below policy floor.
violation[msg] {
  input.intent.action == "AUTO_APPROVE"
  input.customer.fico_score < min_auto_approval_fico
  msg := sprintf("FICO score below auto-approval floor: %v", [input.customer.fico_score])
}

# Require a documented evidence bundle for any customer-impacting credit action.
violation[msg] {
  input.intent.customer_impacting == true
  count(input.intent.evidence_uris) == 0
  msg := "Missing evidence URIs for customer-impacting credit action"
}

allow {
  count(violation) == 0
}

decision := {
  "allow": allow,
  "violations": [msg | violation[msg]],
  "policy_id": "credit_offer_reg_b_v1.0.0",
  "policy_domain": "fair_lending_reg_b"
}

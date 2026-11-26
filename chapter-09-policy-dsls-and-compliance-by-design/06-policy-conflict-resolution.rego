# Agentic AI in Banking, Chapter 9: Policy DSLs and Compliance-by-Design
# Section: Policy Conflict Resolution
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

package banking.conflict_detection

import rego.v1

import data.banking.fair_lending
import data.banking.internal_risk

# A conflict exists when the two policy modules disagree on the same intent.
policy_conflict if {
  fair_lending.allow == false
  internal_risk.allow == true
}

policy_conflict if {
  fair_lending.allow == true
  internal_risk.allow == false
}

conflict_event := {
  "type": "POLICY_CONFLICT",
  "conflicting_packages": ["banking.fair_lending", "banking.internal_risk"],
  "resolution": "BLOCK_AND_ESCALATE",
  "routing": "policy_governance_team",
} if {
  policy_conflict
}

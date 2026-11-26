# Agentic AI in Banking, Chapter 9: Policy DSLs and Compliance-by-Design
# Section: Example OPA Unit Test
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

package banking.credit_offer_test

import rego.v1

import data.banking.credit_offer

test_allows_valid_credit_offer if {
  # CUST-8071 is Acme Manufacturing's golden regression case: a clean $25,000 offer
  # that should clear every fair-lending and threshold check.
  result := credit_offer.decision with input as {
    "intent": {
      "action": "AUTO_APPROVE",
      "customer_impacting": true,
      "scratchpad": "Stable deposit behavior and verified income.",
      "generated_explanation": "Offer based on verified cash-flow behavior.",
      "recommendation_rationale": "Supported by FICO and deposit stability.",
      "evidence_uris": ["evidence://credit/profile/CUST-8071"],
      "parameters": {
        "customer_id": "CUST-8071",
        "offered_credit_limit": 25000
      }
    },
    "customer": {
      "fico_score": 760
    }
  }

  result.allow == true
  count(result.violations) == 0
}

test_blocks_protected_attribute_proxy if {
  # CUST-3477 is a different, unrelated synthetic case used only to prove the gate
  # blocks a zip_code_proxy reference — it is not Acme Manufacturing's file.
  result := credit_offer.decision with input as {
    "intent": {
      "action": "AUTO_APPROVE",
      "customer_impacting": true,
      "scratchpad": "Evaluating customer using zip_code_proxy and deposit behavior.",
      "generated_explanation": "Offer generated.",
      "recommendation_rationale": "Offer generated.",
      "evidence_uris": ["evidence://credit/profile/CUST-3477"],
      "parameters": {
        "customer_id": "CUST-3477",
        "offered_credit_limit": 25000
      }
    },
    "customer": {
      "fico_score": 760
    }
  }

  result.allow == false
  some violation in result.violations
  contains(violation, "zip_code_proxy")
}

test_ordinary_words_are_not_protected_attributes if {
  # "average" and "mortgage" contain "age" but are not a reference to age.
  result := credit_offer.decision with input as {
    "intent": {
      "action": "REFER",
      "customer_impacting": true,
      "scratchpad": "Average balance is stable; no mortgage exposure.",
      "evidence_uris": ["evidence://credit/profile/CUST-8071"],
      "parameters": {"customer_id": "CUST-8071", "offered_credit_limit": 25000}
    }
  }

  result.allow == true
}

test_missing_evidence_field_blocks if {
  result := credit_offer.decision with input as {
    "intent": {
      "action": "REFER",
      "customer_impacting": true,
      "parameters": {"customer_id": "CUST-8071", "offered_credit_limit": 25000}
    }
  }

  result.allow == false
}

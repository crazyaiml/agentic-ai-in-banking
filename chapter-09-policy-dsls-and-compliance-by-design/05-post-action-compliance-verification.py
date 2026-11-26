# Agentic AI in Banking, Chapter 9: Policy DSLs and Compliance-by-Design
# Section: Post-Action Compliance Verification
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

def post_action_verify_credit_offer(
    approved_intent: dict,
    rendered_document_text: str,
) -> tuple[bool, str]:
    approved_apr = approved_intent["parameters"]["offered_apr"]
    if f"{approved_apr}%" not in rendered_document_text:
        return False, (
            f"POST_ACTION_VIOLATION: Rendered document does not contain "
            f"approved APR of {approved_apr}%."
        )
    return True, "POST_ACTION_VERIFIED"

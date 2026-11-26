# Agentic AI in Banking, Chapter 6: Agent Orchestration Patterns
# Section: Minimal Author-Reviewer Scaffold
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Minimal multi-agent review scaffold with an explicit approval token.

from pydantic import BaseModel
from typing import List

class Proposal(BaseModel):
    case_id: str
    proposed_action: str
    rationale: str
    evidence_uris: List[str]

class ReviewDecision(BaseModel):
    approved: bool
    policy_violations: List[str]
    required_changes: List[str]
    approval_token: str | None = None

def author_agent(case_id: str) -> Proposal:
    return Proposal(
        case_id=case_id,
        proposed_action="Generate credit offer narrative for human review",
        rationale="Customer meets preliminary eligibility and cash-flow stability criteria.",
        evidence_uris=["evidence://profile/123", "evidence://policy/credit-offer-v4"]
    )

def reviewer_agent(proposal: Proposal) -> ReviewDecision:
    if not proposal.evidence_uris:
        return ReviewDecision(
            approved=False,
            policy_violations=["Missing evidence"],
            required_changes=["Attach policy and customer evidence before review"]
        )

    if "human review" not in proposal.proposed_action.lower():
        return ReviewDecision(
            approved=False,
            policy_violations=["Direct customer-impacting action without approval"],
            required_changes=["Route action to human approval queue"]
        )

    return ReviewDecision(
        approved=True,
        policy_violations=[],
        required_changes=[],
        approval_token=f"APPROVED::{proposal.case_id}::POLICY_CHECKED"
    )

def secure_output_gateway(proposal: Proposal, decision: ReviewDecision) -> str:
    if not decision.approved or not decision.approval_token:
        return "BLOCKED: proposal failed review"
    return f"PASSED_TO_GATEWAY: {decision.approval_token}"

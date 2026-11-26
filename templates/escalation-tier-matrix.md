# Escalation Tier Matrix

From *Agentic AI in Banking*, Chapter 2: Constrained Delegation in Regulated Systems. Copy and adapt it: the thresholds are example engineering targets, not regulatory numbers, and each institution should calibrate them to its own risk appetite.

## The Four Tiers of Autonomous Agency
A production-grade banking agent must never operate under an amorphous "do your best to solve the problem" directive. Instead, every specialized agent is assigned an architectural constraint profile that maps its available actions to a specific tier of authority based on transaction risk, compliance impact, and dollar value.

The Four Tiers of Autonomous Agency framework guides the agent's decision-making process, ensuring actions are evaluated against risk, policy, and compliance requirements before execution.

**A note on tier numbering:** The tiers are numbered by increasing agent autonomy — Tier 1 carries the lowest autonomy, and Tier 3 (Execute) the highest. Tier 4 does not continue that progression. It is not a "higher autonomy" tier; it is the mandatory response when a situation exceeds the agent's authorized scope. High-risk situations route to Tier 4 Escalate precisely because they require human authority, not agent authority. The diagram above reflects this: the vertical risk axis climbs from Low Risk at the bottom toward High Risk at the top, and the highest-risk path exits the autonomy ladder entirely into a forced human handoff. Readers should resist interpreting the tier numbers as a linear scale from "least capable" to "most capable" — Tier 4 is a circuit breaker, not a promotion.

**A note on terminology across this book:** This four-level scale — Tier 1 Recommend, Tier 2 Decide, Tier 3 Execute, Tier 4 Escalate — is referred to throughout the book as the **Delegation Tier**. Constrained Delegation and its tiers are a framework proposed in this book; no regulation prescribes them. It answers one specific question: *how much autonomy is this agent granted for a given action, right now?* Two other scales appear later in the book and measure different things entirely. Chapter 3 introduces the **Capability Tier** (Tier 1 through Tier 5, plus Tier 2B), which classifies what *kind* of AI system an architecture is — traditional ML, static GenAI, RAG, tool-using, or autonomous multi-agent — independent of how much autonomy it has been granted. Chapter 4 introduces the **Maturity Level** (Level 0 through Level 5), which measures an *institution's* progress toward governed autonomy for a given workflow, not an individual agent's authority. A system can sit at Capability Tier 5 (an autonomous multi-agent architecture) while every one of its outputs is still gated at Delegation Tier 1 (Recommend) — the two scales are independent. Where the book uses a bare "Tier N" outside this chapter, check which of the three scales is meant; later chapters name the scale explicitly to avoid ambiguity.

### Tier 1: Recommend (Human-in-the-Loop)

At this tier, the agent acts strictly as a cognitive accelerator for a human operator. It executes research, synthesizes data from multiple banking systems, applies internal logic, and generates a structured proposal—but it lacks the technical capability or system access to execute any state changes.

- **Banking Example**: A Wealth Management Assistant analyzes a high-net-worth client's portfolio drift against new tax legislation. It drafts a personalized rebalancing strategy and generates the necessary trade orders within an internal system, but the orders sit in a pending state until a licensed advisor explicitly clicks "Approve and Submit."

### Tier 2: Decide (Bounded Autonomy)

The agent is authorized to make autonomous choices, but only within highly strict, predefined, and programmatically verified parameters. The choice is deterministic at the boundary layer, even if probabilistic at the reasoning layer.

- **Banking Example**: A Retail Customer Retention Agent is authorized to issue fee waivers for checking accounts. The model can decide whether to offer a waiver based on the customer's lifetime value narrative, but a hard-coded wrapper checks that the total waiver amount never exceeds $150 per customer per calendar year.

### Tier 3: Execute (Straight-Through Processing)

The agent operates with full transactional autonomy. It can synthesize input, decide on a course of action, and call state-changing enterprise APIs to complete a workflow with zero human intervention. This tier is reserved strictly for low-systemic-risk operations or environments where upstream and downstream runtime guardrails are layered, independently validated and monitored, so that no single control failure can cause material harm. No guardrail should be assumed infallible.

- **Banking Example**: An automated Trade Reconciliation Agent detects an unmatched cash break between internal ledgers and a clearinghouse report. It autonomously parses the unstructured transaction memo, identifies the missing transaction ID, calls the ledger adjustment API to match the entry, and closes the ticket.

### Tier 4: Escalate (The Circuit Breaker)

The most critical tier of an agent's runtime logic is knowing when it can no longer safely operate. An agent must have explicit, hard-coded triggers that force an immediate execution halt and a clean handoff to a human specialist or a legacy deterministic system.

- **Banking Example**: A Commercial Loan Intake Agent processing a loan modification request notices a sudden, material change in the corporate borrower’s beneficial ownership structure that conflicts with known Know Your Customer (KYC) documentation. Rather than attempting to resolve the discrepancy, the agent signs off the ticket, logs its findings, sets its internal state to SUSPENDED, and triggers an alert to the Financial Crime Compliance unit.

#### Common Escalation Trigger Patterns

Escalation should not depend on the model "feeling uncertain." It should be enforced through explicit trigger patterns that move the agent into a suspended state and route the case to a human, deterministic workflow, or specialized control function.

| Trigger Pattern | Example Condition | Required Action |
| --- | --- | --- |
| Low confidence | Model confidence `< 75%` or retrieval groundedness below threshold | Suspend action and route to human review |
| High dollar value | Transaction, waiver, credit offer, or adjustment exceeds delegated ceiling | Escalate to approval queue |
| Protected attribute detected | Race, gender, age, marital status, national origin, or proxy signal appears in decision path | Block execution and send to compliance review |
| Missing source evidence | Recommendation cannot be tied to retrieved document, policy version, or system-of-record field | Reject recommendation and request evidence |
| Conflicting system data | CRM, core ledger, KYC system, and document store disagree on material facts | Halt workflow and open exception case |
| Regulatory keyword detected | OFAC, sanctions, bankruptcy, deceased, fraud alert, adverse action, dispute, complaint | Route to specialized control team |
| Tool payload validation failure | API payload fails schema, range, enum, or authorization validation | Block API call and log policy violation |
| Repeated retry loop | Agent attempts the same failed action multiple times | Trip circuit breaker and terminate session |
| Customer-impacting action | Action changes pricing, credit, fee, account status, or customer communication | Require human approval unless pre-approved under policy |
| Data quality failure | Required field is missing, stale, unverifiable, or below quality threshold | Escalate to data remediation or operations team |

### Why Banking Cannot Tolerate "Hallucinate-and-Fix"

In consumer-facing software, minor hallucination is an acceptable tradeoff for creative fluency. If an AI writing assistant gets a historical date wrong or invents a fictional book title, the user simply deletes the text, adjusts the prompt, and moves on. This workflow relies on a "hallucinate-and-fix" operational model, where the cost of a generation error is near zero, and human editing serves as the primary validation filter.

In regulated banking, the cost of a generation error can be measured in millions of dollars, enforcement actions, or systemic reputational damage.

The Fatal Inference Pipeline illustrates how a single hallucinated fact can propagate through an autonomous system, leading to potentially catastrophic outcomes in a regulated banking environment.

If an enterprise agent hallucinates a factual detail within its internal chain-of-thought—such as falsely concluding that a corporate entity's ultimate beneficial owner is not on an OFAC sanctions list—and subsequently passes that conclusion to an automated sanction-clearing API, the bank has committed a severe regulatory violation the instant the code executes.

Banking systems require Correctness-by-Design. If a retrieved fact cannot be validated against an authoritative source, or the system's calibrated uncertainty about it exceeds a conservative threshold, the system must fail closed: it treats the missing or ambiguous information as a blocking exception and escalates rather than proceeds. In a constrained delegation model, we eliminate "hallucinate-and-fix" by applying three strict engineering constraints:

1. Strict Source Grounding (Zero Semantic Leaps): Every material fact the agent relies on — an amount, an identifier, a sanctions result — must come from a cited source in its retrieved context or from a verified system-of-record lookup, never from the model's parametric memory. Where the task is extractive (copying an account number or a limit), the output can be restricted to values present in that context; where it is synthesis (summarizing a policy), each claim must carry a citation that an evaluator can check. A cryptographic hash on a source proves that the evidence has not been altered, not that it is true, current or legally sufficient, so it complements validation against the system of record and never replaces it. A fact that cannot be traced to such a source is treated as non-existent.
2. Schema Enforcement at the Tool Boundary: Agents do not write raw API payloads. Instead, their outputs are piped through structural validation layers, such as Pydantic schemas or strict JSON schemas, that validate types, ranges, enums, required fields, prohibited fields, and policy constraints before any endpoint is reached. The schema layer is not just a developer convenience. In regulated systems, it becomes a deterministic control surface between probabilistic reasoning and state-changing enterprise APIs.

The following example shows how an agent-generated credit-offer payload can be rejected before it reaches a core offer-management API:

```python
# Schema enforcement example: reject invalid credit-offer payloads before API execution
from enum import Enum
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional

class OfferType(str, Enum):
    BALANCE_TRANSFER = "BALANCE_TRANSFER"
    CREDIT_LIMIT_INCREASE = "CREDIT_LIMIT_INCREASE"
    CASH_BACK_CARD = "CASH_BACK_CARD"

class CreditOfferIntent(BaseModel):
    customer_id: str = Field(..., min_length=8, max_length=32)
    offer_type: OfferType
    proposed_limit: float = Field(..., gt=0, le=25000)
    apr: float = Field(..., ge=0.0, le=36.0)
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    adverse_action_reason: Optional[str] = None
    protected_attribute_used: bool = False

    @field_validator("customer_id")
    @classmethod
    def customer_id_must_not_contain_pii(cls, value: str) -> str:
        # Reject obvious PII-like identifiers. Real implementations should use stronger PII detection.
        if "@" in value or "-" in value:
            raise ValueError("customer_id must be an internal opaque identifier, not email, SSN, or raw PII")
        return value

    @model_validator(mode="after")
    def enforce_policy_constraints(self):
        if self.protected_attribute_used:
            raise ValueError("Offer blocked: protected attribute was detected in decision path")

        if self.confidence_score < 0.85:
            raise ValueError("Offer blocked: confidence score below approval threshold")

        if self.offer_type == OfferType.CREDIT_LIMIT_INCREASE and self.proposed_limit > 10000:
            raise ValueError("Offer blocked: credit-limit increase exceeds autonomous delegation ceiling")

        if self.apr > 29.99 and not self.adverse_action_reason:
            raise ValueError("Offer blocked: high APR requires documented adverse-action or pricing rationale")

        return self

def submit_credit_offer(agent_payload: dict) -> str:
    try:
        validated_offer = CreditOfferIntent(**agent_payload)
        # Only validated_offer should be passed to the protected offer-management API.
        return f"APPROVED FOR API SUBMISSION: {validated_offer.customer_id} / {validated_offer.offer_type}"
    except Exception as exc:
        # Invalid payloads are rejected and escalated instead of being repaired by the agent.
        return f"REJECTED BY SCHEMA GATEWAY: {exc}. Routing to human review."
```

In this pattern, the agent may draft the intent, but the schema decides whether that intent is structurally safe enough to proceed. If the payload contains raw PII, an unsupported offer type, an excessive credit limit, low confidence, or a protected-attribute signal, the request is rejected before the core API is touched.
3. Deterministic Verification of Non-Deterministic Intent: An agent can use natural language to reason through a problem, but its final intent must be compiled into a structured command that is validated by a separate, deterministic policy engine before execution.

### The Systemic Risk of Agent Cascades

In modern banking operations, efficiency is achieved by chaining workflows together. When we replace static, rules-based links with autonomous agents, we introduce a massive, unmapped systemic risk: **The Agent Cascade**.

An agent cascade occurs when the probabilistic output of one autonomous agent serves as the primary unvalidated input for a downstream autonomous agent. Because each agent introduces a small non-zero variance into its processing loop, these variances can compound across a multi-agent chain.

A simple way to reason about this risk is to treat each agent hop as adding both its own uncertainty and the downstream impact of prior uncertainty:

```text
Total Cascade Risk ≈ σ₁ + (σ₁ × σ₂) + (σ₁ × σ₂ × σ₃) + ... + (σ₁ × σ₂ × ... × σₙ)
```

Where:

- `σ₁` is the uncertainty introduced by Agent 1.
- `σ₂` is the uncertainty introduced by Agent 2 after consuming Agent 1's output.
- `σₙ` is the uncertainty introduced by the Nth agent in the workflow.

This is not intended as a precise actuarial formula. It is an engineering mental model. The key idea is that small upstream uncertainty can become operationally material when downstream agents treat the upstream output as verified truth.

The Cascading Agent Error diagram illustrates how small errors in upstream agents can compound and lead to significant operational risks in a regulated banking environment.

Consider a multi-agent back-office workflow designed to optimize intraday liquidity across global legal entities:

- Agent 1 (The Ingestion Agent): Parses unstructured end-of-day bank statements from regional counterparty banks. It reads a complex multi-currency sweep report and incorrectly formats an ambiguous transaction identifier because of a layout change in the source PDF. It logs the transaction as a confirmed credit instead of a pending ledger sweep.

- Agent 2 (The Cash Forecasting Agent): Consumes the output from Agent 1. Seeing a massive confirmed credit, it runs an internal optimization loop and determines that the bank has excess cash reserves in its European entity. It triggers an automated recommendation to reallocate capital.

- Agent 3 (The Execution Agent): Consumes the output of Agent 2. Operating under an automated Tier 3 (Execute) profile for liquidity optimization, it generates a real-time, large-value cross-border wire transfer to move funds out of the Eurozone ledger.

By the time a human controller views the dashboard, the bank has executed a massive, unnecessary, and potentially destabilizing capital movement based on a single token-parsing error at the very beginning of the cascade. The failure was not caused by a bug in the code; it was an emergent systemic failure caused by unmitigated stochastic compounding.

To prevent agent cascades from threatening operational stability, architects must enforce isolation perimeters between agents. Every node in a multi-agent sequence must treat the output of an upstream agent with the same level of zero-trust skepticism that it would apply to data arriving from an unverified third-party network.

Before Agent 2 accepts the data payload from Agent 1, a deterministic data-validation gateway must verify that the transaction types, balances, and cryptographically signed audit logs reconcile perfectly against core ledger realities. If the upstream data cannot be deterministically verified against the system of record, the cascade must be immediately short-circuited.

### Implementation Spotlight: The Policy Gatekeeper Pattern

To enforce Constrained Delegation at the runtime code layer, banks utilize the Policy Gatekeeper Pattern. This separates the agent's reasoning loop from the tool-execution wrapper.

The agent does not directly call an external function. Instead, it generates an Intent Payload. This payload is intercepted by a deterministic gatekeeper component that evaluates the intent against a localized, immutable ruleset before issuing the final outbound API token.

```python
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
```

By ensuring that the application code wrapping the model enforces these boundaries, the bank can comfortably harvest the contextual power of the agent's reasoning loop while eliminating the operational and regulatory risks of unbounded execution.

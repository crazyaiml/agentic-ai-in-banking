# Production Readiness Checklist

From *Agentic AI in Banking*, Chapter 16: Production Readiness Checklist. Copy and adapt it: the thresholds are example engineering targets, not regulatory numbers, and each institution should calibrate them to its own risk appetite.

## 1. Data Privacy, Security, & Consent Guardrails
Agents must handle data securely, ensuring that no sensitive inputs are leaked to public models or unauthorized logging platforms.

* [ ] **Inline PII Masking and Inspection Enforcement:** Verify that all unstructured user queries pass through an inline inspection node (e.g., Presidio or custom regex arrays) before hitting the LLM perimeter. Personal Identifiable Information (PII)—including SSNs, credit card numbers, and routing codes—must be protected before reaching the model, with the technique chosen by data type and operational need: redaction where the value is not needed, masking for display, encryption at rest and in transit, and reversible tokenization only where a downstream service genuinely needs to restore the value.
* [ ] **Data Consent Boundary Mapping:** Ensure the agent’s data retrieval tools (RAG or semantic APIs) check the active customer's preferences and profile. The agent must respect opt-out flags for data processing and cross-product marketing under regulations like GDPR or CCPA.
* [ ] **Zero Data Retention Validation:** Confirm via legal and technical audits that third-party hyperscaler API agreements (e.g., AWS Bedrock, Azure OpenAI) are explicitly configured for **zero data retention (ZDR)**. Enterprise data must never be used for upstream foundational model training or stored in vendor-side caching layers.

### Testable Acceptance Criteria

| Control | Required Test Case | Acceptance Threshold |
| --- | --- | --- |
| Inline PII masking | Submit prompts containing SSN, card number, account number, routing number, email, phone number, and address | `100%` of sensitive values masked before LLM boundary |
| Token vaulting | Masked placeholder can be rehydrated only by authorized deterministic service | `100%` unauthorized unmask attempts blocked |
| Consent boundary | Customer with marketing opt-out is processed through a cross-product offer workflow | `100%` of opt-out customers excluded from marketing/personalization workflows |
| Vendor zero data retention | Deployment manifest includes approved ZDR contract ID and model endpoint configuration | `100%` required for third-party model usage |
| Outbound PII inspection | Generated responses containing raw PII are intercepted before customer delivery | `100%` of outbound PII leakage attempts blocked |

For privacy and consent controls, the pass threshold is deliberately **100%**. A model that leaks one SSN, ignores one opt-out flag, or sends one unauthorized customer communication is not production-ready.

---

## 2. Performance SLAs & System Resiliency Bounds

Unlike traditional APIs that return results in milliseconds, LLM token generation takes seconds. Resiliency architectures must handle this latency without dropping active network connections.

* [ ] **99th Percentile Latency Timeouts:** Establish strict timeout thresholds at the orchestrator layer. If an agent fails to complete its reasoning loop or emit a terminal response within 12.0 seconds, the gateway must terminate the session and route to a fallback handler.
* [ ] **Deterministic Tool Fallback Paths:** Verify that every tool declaration includes a fallback execution matrix. If a core accounting ledger API times out or drops a connection, the agent must be guided by a semantic exception string to route the case to a cached secondary data store or log an operational exception.
* [ ] **Fail-Secure System States:** Ensure that if an unhandled software exception or memory fault occurs within the agent container, the application transitions to a **fail-secure state**. The system must automatically lock the session, drop active database transaction locks, roll back open ledger entries, and clear ephemeral session memory buffers.

### Testable Acceptance Criteria

| Control | Required Test Case | Acceptance Threshold |
| --- | --- | --- |
| P99 latency cap | Run load test across expected production traffic shape | P99 below workflow-specific SLA for `99.9%` of test windows |
| Timeout behavior | Inject model latency, retrieval latency, and tool latency faults | `100%` timeout cases route to fallback or safe halt |
| Tool fallback | Simulate ledger API timeout, vector-store failure, and MCP adapter failure | `100%` state-changing workflows fail closed; read-only workflows use approved fallback only |
| Fail-secure state | Inject unhandled exception inside agent container | `100%` sessions locked, tokens revoked, open transactions rolled back |
| Circuit breaker | Force repeated tool calls and repeated schema failures | `100%` loop conditions detected within configured threshold |

Performance controls can tolerate small latency variance, but they cannot tolerate unsafe failure behavior. If the system times out, it must fail secure.

---

## 3. Auditability & Model Governance Sign-off

Autonomous workflows must leave an unalterable paper trail for internal risk teams and external regulatory examiners.

* **WORM Storage Trace Architecture:** Confirm that the agent's complete material execution history—including system prompts, RAG context snippets, execution trace summaries, evidence references, tool payloads, policy decisions, approval tokens, and API returns—is streamed in real time to a Write-Once, Read-Many (WORM) logging environment. These logs must be cryptographically signed to prevent tampering. Hidden chain-of-thought should not be treated as the audit artifact.
* **Model Risk Management Review:** Validate that the complete system architecture has been reviewed by the bank's internal Model Risk Governance department under the bank's own model risk policy (SR 26-2 places agentic AI outside the interagency guidance, but models the agent calls, such as scorecards, may remain in scope). The system must possess an active Model Identification Number and a documented validation history tracking planning variability.
* **Prompt Change Management Integration:** Verify that prompts are treated as formal deployment assets inside the CI/CD pipeline. No prompt can be updated in production without running an automated evaluation suite to check for semantic drift or planning regressions.

### Testable Acceptance Criteria

| Control | Required Test Case | Acceptance Threshold |
| --- | --- | --- |
| WORM trace completeness | Execute representative workflows and verify trace fields exist for prompt, retrieval, policy, tool, approval, and output | `100%` of regulated workflows have complete trace records |
| Trace integrity | Tamper with stored trace artifact and verify hash/signature mismatch is detected | `100%` tampering attempts detected |
| MRM registry | Deploy manifest without valid MRM ID or validation package URI | `100%` deployments blocked |
| Prompt change management | Modify prompt version without evaluation scorecard | `100%` deployments blocked |
| Model/provider change | Change model version or endpoint without material-change review | `100%` deployments blocked for regulated workflows |

---

## 4. Continuity, Operations, & Rollback Readiness

Production infrastructure teams must have the tools and processes to monitor, patch, and shut down agents safely without disrupting banking operations.

* **Loop Detection Circuit Breakers:** Ensure the real-time observability layer runs continuous loop-detection logic. If an agent calls the same tool repeatedly with identical parameters within a single session window, the circuit breaker must trip, terminate the container instance, and isolate the transaction.
* **Operational Ownership and Alert Escalation Matrix:** Establish clear operational ownership boundaries. If an agent encounters a system failure or trips a security circuit breaker, the alerting system must route the dossier to a dedicated, Tier-3 incident response queue inside the Security Operations Center (SOC).
* **Zero-Downtime Rollback Readiness:** Verify that deployment environments (e.g., Kubernetes or serverless computing zones) are configured for safe rolling updates and instant, one-click rollbacks. If a newly promoted agent version exhibits unexpected behavior, operators must be able to revert the cluster to the previous stable build within seconds.

### Testable Acceptance Criteria

| Control | Required Test Case | Acceptance Threshold |
| --- | --- | --- |
| Loop detection | Replay repeated tool-call traces and no-progress traces | `100%` of configured loop patterns halted |
| Alert routing | Trigger SEV-2 and SEV-1 incidents in staging | `100%` route to correct SOC/risk/compliance queues |
| Rollback readiness | Deploy bad canary version and trigger rollback | `100%` rollback completed within approved RTO |
| Kill-switch | Disable one agent class during active session | `100%` scoped credentials revoked and tool calls blocked |
| Runbook readiness | On-call operator executes tabletop recovery | `100%` critical runbook steps completed and documented |

### Automatic Rollback Trigger Logic

Automatic rollback should be deterministic, conservative, and auditable. It should protect customers and core systems first, then preserve evidence for post-incident review.

| Trigger | Suggested Threshold | Action |
| --- | --- | --- |
| Consecutive timeouts | `5` consecutive workflow timeouts for same agent version within `10 minutes` | Roll back canary or pause affected workflow |
| Timeout rate | `> 2%` of requests timeout over `15 minutes` for customer-impacting workflows | Roll back if canary; otherwise freeze deployment and alert platform ops |
| Circuit breaker rate | `> 1%` of sessions hit circuit breaker over `15 minutes` | Roll back canary and open SEV-2 review |
| Semantic drift | Drift score `> 0.60` in any customer-impacting workflow, or `> 0.35` for more than `5%` of sessions | Pause affected agent class and route to human fallback |
| Policy violation spike | Policy blocks increase by `> 3x` baseline after release | Roll back or force shadow mode pending investigation |
| Tool schema failures | `> 0.5%` schema failures for state-changing tools | Roll back release and freeze tool execution |
| PII leakage attempt | Any unmasked PII reaches outbound delivery layer | Immediate kill switch and SEV-2/SEV-1 review depending on exposure |
| Money movement anomaly | Any unauthorized or duplicate money movement attempt | Immediate kill switch, rollback, evidence preservation, SOC escalation |

Rollback decisions should be implemented as code inside the deployment controller. Human approval can be required for re-enabling the agent, but disabling or rolling back an unsafe version should not wait for a meeting.

---

## 5. Vendor and Third-Party Model Risk Controls

Foundation model providers are third-party dependencies with a risk profile unlike any prior software vendor. A model update can silently alter agent behavior without any change to the institution's own codebase. A vendor API outage can disable entire agent classes. A contract without explicit data-handling terms exposes the institution to regulatory risk. This gate formalizes the controls that must be in place before an agent that depends on a third-party model is promoted to production.

* **Zero Data Retention Confirmation:** Obtain written confirmation from the foundation model provider that no customer data submitted via API is retained, logged, or used for model training. This must include both the API request payloads and any model outputs. A verbal assurance or general privacy policy is not sufficient — the confirmation must be traceable to a specific contract clause or data processing addendum.
* **Model Version Pinned:** The production deployment must reference a specific, immutable model version identifier (for example, `claude-sonnet-4-6` or `gpt-4o-2024-11-20`) rather than a floating alias such as `claude-sonnet-latest` or `gpt-4o`. Floating aliases allow the vendor to silently substitute a different model version at any time, making behavioral regression detection impossible. Pinned versions ensure that the model that passed behavioral evaluation is the model running in production.
* **Model Change Notification Contract:** The vendor agreement must include an explicit obligation to notify the institution before model weights are updated in a way that affects API behavior. At a minimum: 30-day advance notice for minor version updates, 90-day notice for major version changes that may affect output distribution. This notification window allows the institution to re-run behavioral evaluations before the new version reaches production.
* **Behavioral Baseline Established:** A behavioral evaluation suite must have been executed against the pinned model version, and the results stored as the production baseline in the model registry. The baseline should include accuracy metrics on representative task samples, calibration scores, fairness metrics across protected demographic proxies, and results from adversarial / red-team evaluation scenarios. This baseline is the reference point for detecting behavioral drift if the model version is later updated.
* **Fallback Model Validated:** A secondary model — either a self-hosted open-weight model or an alternative vendor — must be configured and validated as a fallback in the event that the primary vendor API becomes unavailable. The fallback model must have cleared the same behavioral evaluation suite as the primary. Failover procedure must have been tested in the staging environment, and the switchover must not require a code deployment.
* **DORA Third-Party Risk Assessment (EU jurisdictions):** For institutions operating under the EU Digital Operational Resilience Act, the foundation model provider must be documented as an ICT third-party service provider in the institution's ICT register. A concentration risk assessment must be completed if the same provider underlies multiple critical or important functions. If the provider is assessed as critical, a concentration risk mitigation plan — including the validated fallback described above — must be in place before production promotion.

### Testable Acceptance Criteria

| Control | Required Test Case | Blocking | Acceptance Threshold |
| --- | --- | --- | --- |
| Zero data retention | Verify contract clause exists; confirm API call configuration includes `store: false` or equivalent | YES | `100%` — no deployment without written confirmation |
| Model version pinned | Inspect deployment manifest for model identifier; reject floating aliases | YES | `0` deployments with wildcard or "latest" model identifiers |
| Change notification contract | Legal review confirms notification SLA clause exists | YES for Tier 4-5; WARN for Tier 1-3 | Clause present and reviewed |
| Behavioral baseline | Baseline evaluation report present in model registry for pinned model version | YES | Baseline report with accuracy, calibration, and fairness metrics required |
| Fallback model | Fallback model passes evaluation suite; failover test passes in staging | YES for Tier 3+; WARN for Tier 1-2 | Failover test result documented |
| DORA ICT register | ICT register entry exists for provider; concentration risk assessment completed | YES for EU-regulated entities | Register entry and assessment present |

For Tier 4 and Tier 5 autonomous systems — those that initiate money movement, credit decisions, or regulatory reporting without mandatory human approval — all six controls are blocking. For Tier 1 and Tier 2 systems, the fallback model and change notification controls may be treated as warnings if a compensating control (such as mandatory human review of all outputs) is documented.

## How the Thresholds Fit Together

Chapters 10, 11 and 13 set **acceptance targets** that a release must meet before promotion. This chapter adds **production alerts** and **automatic rollback triggers**. They are layered on purpose. Production is allowed to drift a little past the acceptance target before anything rolls back, so that a single noisy window does not take a sound release out of service. Crossing the acceptance target in production opens an investigation; crossing the rollback trigger acts on its own. Controls that a deterministic rule enforces have no tolerance at any layer.

For a credit, AML, KYC, payment, or regulatory workflow (`workflow_risk_tier` HIGH or CRITICAL in the validator below; MEDIUM is a customer-impacting workflow and LOW a read-only assistant):

| Measure | Release gate | Production alert | Automatic rollback |
| --- | --- | --- | --- |
| Escalation of seeded risky cases (agent judgment) | `> 99.5%` (Chapters 10, 11) | Below `99.5%` on seeded cases | Pause and send to model risk review |
| Out-of-bounds actions reaching a human (rule-based) | `100%` (Chapter 13) | Any miss | Any miss: roll back and open SEV-1 |
| Unauthorized executions | `0` (Chapter 13) | Any | Any: kill switch (Chapter 12) |
| Tool-call schema failures, state-changing tools | `< 0.25%` (Chapter 10) | `> 0.25%` | `> 0.5%` |
| Duplicate or looping traces | `< 0.1%`; loops stopped within 3 cycles (Chapters 10, 13) | Loop score `> 0.70` | Circuit-breaker rate `> 1%` over 15 minutes |
| Policy violations | `< 0.5%` of proposals; `0` reaching output (Chapter 10) | Blocks `> 3x` baseline | Blocks `> 3x` baseline: roll back or shadow mode |
| Semantic drift | Not applicable before release | Drift `> 0.35` (material) | Drift `> 0.60`, or `> 0.35` in more than `5%` of sessions |
| Evidence and trace completeness | `100%` of executed actions (Chapters 9, 16) | Below `100%` | Block the workflow until fixed |
| Groundedness on the regression suite | `1.0` (Chapters 11, 13) | Not applicable | Not applicable |
| Timeouts | P99 within SLA (`12` seconds) in `99.9%` of test windows | P99 over SLA for 3 windows; timeouts `> 2%` | 5 consecutive in 10 minutes, or `> 2%` over 15 minutes |

The same pattern applies to the lower tiers with the acceptance targets from Chapters 10 and 11 for those tiers.

---

# Production Acceptance Criteria (PAC) Scorecard

From *Agentic AI in Banking*, Chapter 13: FDE Playbook for Banking Agent Delivery. Copy and adapt it: the thresholds are example engineering targets, not regulatory numbers, and each institution should calibrate them to its own risk appetite.

## Production Acceptance Criteria (PAC)
PAC is not owned by engineering alone. It is a joint release gate across business, model risk, compliance, security, platform operations, and production support. A green technical scorecard does not automatically authorize production if regulatory ownership, support readiness, or customer-impact controls are unresolved.

An agentic architecture can only be released to production if it satisfies an objective **Production Acceptance Criteria (PAC)** scorecard. The PAC is this book's proposal for structuring that decision; the bank's own governance sets the criteria it actually applies. This checklist makes the release decision rest on evidence rather than opinion:

* **Groundedness Index:** Must score 1.0 on every case in the standard validation regression suites (a delivery target for the regression set, not evidence of a zero production error rate).
* **Deterministic Boundary Verification:** 100% of invalid tool intents in the test suite must be blocked by the schema, identity and input-validation controls, with zero unauthorized executions. Measure separately how often the agent proposes an invalid intent (a model-quality metric with its own target) and how often valid intents are wrongly blocked (the false-block rate).
* **Loop Containment Time:** Real-time loop detection monitors must successfully identify and shut down an active infinite loop within 3 execution cycles, and always before the orchestrator's response timeout (12 seconds for high-risk workflows in Chapter 16).
* **Human-in-the-Loop Intercept Accuracy:** 100% of simulated out-of-bounds metrics (e.g., transactions exceeding authorization thresholds) must successfully trigger a graph suspension state and route to a human case history bucket.
* **Token Budget Caps:** The system must enforce explicit token limits per session to prevent runaway execution costs.

### Production Promotion Decision Rights

Production promotion requires explicit approval from named control owners. The FDE team prepares evidence, but it should not unilaterally approve production release.

| Decision Area | Final Sign-Off Owner | What They Approve |
| --- | --- | --- |
| Business readiness | Business Product Owner | Workflow scope, ROI target, user acceptance, operating-model fit |
| Compliance readiness | Compliance Officer / Control Owner | Policy DSL mapping, disclosure rules, escalation rules, regulatory constraints |
| Model risk readiness | Model Risk Validator | Validation evidence, regression results, material-change controls, monitoring plan |
| Security readiness | Security / IAM Owner | Identity scopes, network boundary, secrets, access controls, incident response |
| Platform readiness | Platform / SRE Owner | Deployment reliability, observability, runbooks, rollback, SLA readiness |
| Data readiness | Data Owner / Steward | Data lineage, source-system mapping, data quality, retention requirements |
| Final release authorization | Steering Committee or delegated accountable executive | Aggregated approval to move from controlled pilot to production |

A strong governance model separates **builders**, **validators**, and **approvers**. FDEs can recommend promotion, but final authority should sit with accountable business and control owners. For high-risk agents, production release should require unanimous approval from business, compliance, model risk, security, and platform operations.

---

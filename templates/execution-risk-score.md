# Execution Risk Score (ERS) and Routing Bands

From *Agentic AI in Banking*, Chapter 10: Model Risk Management for Agentic AI. Copy and adapt it: the thresholds are example engineering targets, not regulatory numbers, and each institution should calibrate them to its own risk appetite.

### Execution Risk Score Formula
The Execution Risk Score (ERS) should be deterministic, explainable, and auditable. It should not be another black-box model. A simple weighted score is often sufficient for routing decisions.

```text
ERS = (0.30 × DollarRisk)
    + (0.25 × ProductComplexity)
    + (0.20 × CascadeRisk)
    + (0.15 × SemanticUncertainty)
    + (0.10 × CustomerImpact)
```

Each component is normalized from `0.0` to `1.0`:

| Component | Meaning | Example Normalization |
| --- | --- | --- |
| `DollarRisk` | Financial exposure or transaction size | `$0 = 0.0`, threshold amount or above = `1.0` |
| `ProductComplexity` | Regulatory and operational complexity of the product | Deposit inquiry = `0.1`, commercial credit = `0.8`, AML/KYC = `0.9` |
| `CascadeRisk` | Number and criticality of downstream agents/tools | Single read-only tool = `0.1`, multi-agent workflow = `0.8` |
| `SemanticUncertainty` | Low confidence, weak retrieval, ambiguity, missing evidence | High confidence = `0.1`, missing evidence = `0.9` |
| `CustomerImpact` | Whether the action affects customer pricing, credit, account status, fees, or communication | Read-only = `0.0`, customer-impacting = `0.8-1.0` |

Routing bands:

| ERS Range | Routing Decision |
| --- | --- |
| `≤ 0.25` | Auto-execute if schema and policy gates pass |
| `> 0.25` to `0.50` | Execute with enhanced logging or post-review sampling |
| `> 0.50` to `0.75` | Require human approval before execution |
| `> 0.75` | Halt and route to risk/compliance specialist |

### Example ERS Calculations
| Scenario | DollarRisk | ProductComplexity | CascadeRisk | SemanticUncertainty | CustomerImpact | ERS | Routing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Read-only balance explanation | 0.00 | 0.10 | 0.10 | 0.10 | 0.00 | 0.06 | Auto-execute with logs |
| $75 fee waiver | 0.10 | 0.20 | 0.20 | 0.20 | 0.50 | 0.20 | Auto-execute if policy passes |
| $25,000 credit offer narrative | 0.50 | 0.80 | 0.50 | 0.40 | 0.90 | 0.60 | Human approval required |
| KYC case with unresolved trust | 0.20 | 0.90 | 0.80 | 0.80 | 0.70 | 0.635 | Human approval / compliance review |
| Potential sanctions-related transaction | 0.70 | 1.00 | 0.90 | 0.70 | 1.00 | 0.845 | Halt and route to specialist |

**Running Case: Scoring Acme Manufacturing's Offer.** The "$25,000 credit offer narrative" row above is not hypothetical. It is the exact ERS profile SuperML Bank's model risk function calculated when validating the Personalized Credit Offer Agent against Acme Manufacturing's file in Chapter 14. `DollarRisk` sits at 0.50 because the offer is mid-range relative to Acme's segment ceiling; `ProductComplexity` is high because a commercial line increase carries more regulatory weight than a deposit lookup; `CustomerImpact` is 0.90 because the offer directly changes Acme's available credit and pricing. The resulting ERS of 0.60 (0.15 + 0.20 + 0.10 + 0.06 + 0.09) is precisely why Acme's offer routed to a human underwriter in Chapter 14 rather than straight-through processing — the score, not a judgment call about Acme specifically, decided that.

### Sensitivity Analysis
ERS weights should be calibrated, not guessed. A small change in weights can materially change how often cases route to humans.

| Weight Change | Expected Effect | Risk |
| --- | --- | --- |
| Increase `DollarRisk` from 0.30 to 0.40 | More high-value transactions route to review | Higher operational queue volume |
| Decrease `SemanticUncertainty` from 0.15 to 0.05 | Fewer ambiguous cases escalate | Higher risk of weak-evidence execution |
| Increase `CustomerImpact` from 0.10 to 0.25 | More customer-facing actions require approval | Slower servicing and credit workflows |
| Increase `CascadeRisk` from 0.20 to 0.35 | More multi-agent workflows halt early | Less automation benefit for complex workflows |

MRM should run sensitivity analysis against historical and synthetic cases before approving ERS weights. The calibration objective is not to minimize escalations. It is to route the right cases to the right level of oversight.

3. **Dynamic Routing:**
   * If the ERS falls below the bank's auto-execution threshold, the transaction moves directly to automated tool processing.
   * If the ERS violates a safety limit or registers as a novel, unmapped planning sequence, the execution is instantly paused, and the complete session token state is routed onto a human risk officer's validation queue.

# Agentic AI in Banking — Companion Repository

Code and templates that accompany the book *Agentic AI in Banking: Production Architecture, Governance, and Risk Management for Regulated Financial Services* by Bhanu Pratap Singh.

## What is here

| Folder | Chapter | Listings |
| --- | --- | --- |
| [`chapter-02-constrained-delegation-in-regulated-systems/`](chapter-02-constrained-delegation-in-regulated-systems/) | 2. Constrained Delegation in Regulated Systems | 2 |
| [`chapter-03-agentic-ai-vs-genai-vs-traditional-ml/`](chapter-03-agentic-ai-vs-genai-vs-traditional-ml/) | 3. Agentic AI vs. GenAI vs. Traditional ML | 3 |
| [`chapter-05-banking-agent-reference-architecture/`](chapter-05-banking-agent-reference-architecture/) | 5. Banking Agent Reference Architecture | 1 |
| [`chapter-06-agent-orchestration-patterns/`](chapter-06-agent-orchestration-patterns/) | 6. Agent Orchestration Patterns | 6 |
| [`chapter-08-tool-use-apis-mcp-and-enterprise-integration/`](chapter-08-tool-use-apis-mcp-and-enterprise-integration/) | 8. Tool Use, APIs, MCP, and Enterprise Integration | 10 |
| [`chapter-09-policy-dsls-and-compliance-by-design/`](chapter-09-policy-dsls-and-compliance-by-design/) | 9. Policy DSLs and Compliance-by-Design | 6 |
| [`chapter-10-model-risk-management-for-agentic-ai/`](chapter-10-model-risk-management-for-agentic-ai/) | 10. Model Risk Management for Agentic AI | 2 |
| [`chapter-11-evaluation-validation-and-red-teaming/`](chapter-11-evaluation-validation-and-red-teaming/) | 11. Evaluation, Validation, and Red-Teaming | 2 |
| [`chapter-12-observability-auditability-and-incident-response/`](chapter-12-observability-auditability-and-incident-response/) | 12. Observability, Auditability, and Incident Response | 8 |
| [`chapter-14-case-study-personalized-credit-offer-agent/`](chapter-14-case-study-personalized-credit-offer-agent/) | 14. Case Study: Personalized Credit Offer Agent | 5 |
| [`chapter-15-case-study-fraud-investigation-copilot/`](chapter-15-case-study-fraud-investigation-copilot/) | 15. Case Study: Fraud Investigation Copilot | 3 |
| [`chapter-16-production-readiness-checklist/`](chapter-16-production-readiness-checklist/) | 16. Production Readiness Checklist | 2 |

**[`templates/`](templates/)** — editable versions of the book's checklists and scorecards:

- [Escalation Tier Matrix](templates/escalation-tier-matrix.md) (Chapter 2)
- [Execution Risk Score (ERS) and Routing Bands](templates/execution-risk-score.md) (Chapter 10)
- [MRM Schema Change Review Checklist](templates/mrm-schema-change-review-checklist.md) (Chapter 10)
- [Evaluation Quality Gates](templates/evaluation-quality-gates.md) (Chapter 11)
- [Production Acceptance Criteria (PAC) Scorecard](templates/production-acceptance-criteria.md) (Chapter 13)
- [Production Readiness Checklist](templates/production-readiness-checklist.md) (Chapter 16)

## How to use this code

The listings show architectural patterns: schema enforcement at the tool boundary, policy-as-code, orchestration guards, audit records, evaluation harnesses. They are deliberately small and leave out what a production system needs: authentication, secrets management, error handling, persistence, monitoring, and your institution's own controls. The book explains the simplifications next to each listing.

Python listings target Python 3.11+; some need `pydantic` v2 (`pip install pydantic`). Each file runs on its own from its folder. A listing that extends an earlier one (in Chapter 8, the MCP tool server scaffold) imports it from a copy beside it. Listings that are conceptual sketches (for example the LangGraph-style scaffolds) say so in their opening comment.

The Chapter 16 readiness validator takes a deployment manifest; two samples are included:

```bash
cd chapter-16-production-readiness-checklist
python 01-implementation-blueprint-the-deployment-validation-runner.py deployment-manifest.example.json   # authorized
python 01-implementation-blueprint-the-deployment-validation-runner.py deployment-manifest.failing.json   # rejected
```

`tests/` checks that every Python listing does what the book says it does (valid input passes, each control blocks what it should, at and just past its limit): `pip install pydantic pytest && pytest tests/`.

The Rego policies use OPA 1.0 syntax with `import rego.v1`, so they run on Open Policy Agent 0.59 or later. Run the Chapter 9 policy's unit tests with:

```bash
opa test chapter-09-policy-dsls-and-compliance-by-design/01-*.rego chapter-09-policy-dsls-and-compliance-by-design/04-*.rego
```

## Disclaimer

This repository is provided for educational and illustrative purposes only. It is not legal, regulatory, compliance or financial advice, and it has not undergone production security testing, independent model validation or regulatory assessment. Before adopting any pattern, apply your institution's secure software development lifecycle, threat modelling, model risk management and legal review. Customers, banks and data in the examples (such as Acme Manufacturing and SuperML Bank) are fictional.

## Errata

Corrections to the book and to this code, including changes in the regulations the book discusses, are listed in [ERRATA.md](ERRATA.md). To report an error, open an issue with the chapter and page number.

## License

The code and templates are released under the MIT License (see [LICENSE](LICENSE)). The book itself is copyrighted and is not covered by this license.

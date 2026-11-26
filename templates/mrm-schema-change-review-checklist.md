# MRM Schema Change Review Checklist

From *Agentic AI in Banking*, Chapter 10: Model Risk Management for Agentic AI. Copy and adapt it: the thresholds are example engineering targets, not regulatory numbers, and each institution should calibrate them to its own risk appetite.

#### MRM Schema Change Review Checklist
Before approving a tool schema, tool description, or ontology change, MRM teams should require evidence for the following:

| Review Item | MRM Question |
| --- | --- |
| Business purpose | What business workflow does this schema support? |
| Tool risk classification | Is the tool read-only, customer-impacting, money-moving, or compliance-impacting? |
| Parameter definitions | Are all parameters clearly defined and mapped to systems of record? |
| Data sensitivity | Does any parameter include PII, confidential data, protected attributes, or proxy variables? |
| Bounds and constraints | Are numeric limits, enums, date ranges, and required fields explicit? |
| Evidence requirement | Does the tool require evidence URIs for customer-impacting actions? |
| Human approval | Which conditions require manual review or approval? |
| Backward compatibility | Will existing prompts, tests, tools, or policies break? |
| Regression test coverage | Are golden cases, adversarial cases, and boundary cases included? |
| Monitoring impact | What new metrics, logs, traces, and alerts are required? |
| Rollback plan | Can the schema or description be reverted without breaking active workflows? |

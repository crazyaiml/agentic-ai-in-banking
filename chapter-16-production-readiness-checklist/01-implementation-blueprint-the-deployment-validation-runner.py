# Agentic AI in Banking, Chapter 16: Production Readiness Checklist
# Section: Implementation Blueprint: The Deployment Validation Runner
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Dict, List, Optional
import json
import sys


class Severity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    BLOCKER = "BLOCKER"


@dataclass
class ValidationFailure:
    gate: str
    control_id: str
    severity: Severity
    message: str
    remediation: str


@dataclass
class GateResult:
    gate: str
    passed: bool
    failures: List[ValidationFailure] = field(default_factory=list)


@dataclass
class DeploymentManifest:
    agent_id: str
    version_tag: str
    environment: str
    workflow_risk_tier: str  # LOW, MEDIUM, HIGH, CRITICAL

    # Gate 1: Privacy/security
    pii_masking_enabled: bool
    outbound_pii_inspection_enabled: bool
    token_vault_enabled: bool
    consent_check_enabled: bool
    vendor_zero_data_retention: bool
    vendor_zdr_contract_id: Optional[str]

    # Gate 2: Performance/resiliency
    latency_timeout_seconds: float
    p99_latency_seconds: float
    timeout_rate_percent: float
    fallback_paths_configured: bool
    fail_secure_enabled: bool
    circuit_breaker_enabled: bool

    # Gate 3: Audit/governance
    mrm_id: str
    model_registry_id: str
    prompt_version: str
    evaluation_scorecard_uri: Optional[str]
    worm_trace_enabled: bool
    trace_signature_enabled: bool
    trace_completeness_percent: float
    material_change_review_complete: bool

    # Gate 4: Continuity/rollback
    rollback_script_configured: bool
    last_rollback_test_passed: bool
    kill_switch_enabled: bool
    soc_escalation_configured: bool
    runbook_uri: Optional[str]

    # Gate 5: Vendor and third-party model risk
    vendor_risk: Optional[Dict[str, Any]] = field(default_factory=dict)
    # Expected vendor_risk fields:
    #   model_version_pinned: bool          — True if deployment uses a specific pinned version
    #   pinned_model_id: str                — e.g. "claude-sonnet-4-6", never "latest"
    #   zero_data_retention_confirmed: bool — Written/contract confirmation from vendor
    #   zdr_contract_clause_ref: str        — Contract reference ID or section
    #   change_notification_contract: bool  — Vendor obligated to notify before weight updates
    #   behavioral_baseline_uri: str        — URI to baseline evaluation report in model registry
    #   fallback_model_validated: bool      — Secondary model passed evaluation suite
    #   fallback_failover_tested: bool      — Failover procedure tested in staging
    #   dora_ict_register_entry: bool       — Provider in ICT register (EU entities only)
    #   dora_concentration_risk_assessed: bool

    # Runtime rollback triggers from canary/shadow observations
    consecutive_timeouts_10m: int = 0
    circuit_breaker_rate_percent_15m: float = 0.0
    semantic_drift_max: float = 0.0
    semantic_drift_rate_over_035_percent: float = 0.0
    policy_block_rate_multiplier: float = 1.0
    state_changing_schema_failure_rate_percent: float = 0.0
    outbound_pii_leak_count: int = 0
    money_movement_anomaly_count: int = 0


class ProductionReadinessValidator:
    def __init__(self, manifest: DeploymentManifest):
        self.manifest = manifest
        self.failures: List[ValidationFailure] = []

    def _fail(self, gate: str, control_id: str, message: str, remediation: str, severity: Severity = Severity.BLOCKER) -> None:
        self.failures.append(
            ValidationFailure(
                gate=gate,
                control_id=control_id,
                severity=severity,
                message=message,
                remediation=remediation,
            )
        )

    def validate_data_privacy_security(self) -> GateResult:
        gate = "GATE_1_DATA_PRIVACY_SECURITY"
        before = len(self.failures)

        if not self.manifest.pii_masking_enabled:
            self._fail(gate, "PII_MASKING", "Inline PII masking is disabled.", "Enable inline masking before LLM boundary.")
        if not self.manifest.outbound_pii_inspection_enabled:
            self._fail(gate, "OUTBOUND_PII", "Outbound PII inspection is disabled.", "Enable outbound DLP/PII inspection.")
        if not self.manifest.token_vault_enabled:
            self._fail(gate, "TOKEN_VAULT", "Token vaulting is disabled.", "Enable encrypted session-scoped token vault.")
        if not self.manifest.consent_check_enabled:
            self._fail(gate, "CONSENT", "Consent boundary checks are disabled.", "Enable consent/opt-out enforcement in retrieval and personalization tools.")
        if not self.manifest.vendor_zero_data_retention:
            self._fail(gate, "ZDR", "Vendor zero-data-retention is not enabled.", "Use approved ZDR endpoint or private model deployment.")
        if self.manifest.vendor_zero_data_retention and not self.manifest.vendor_zdr_contract_id:
            self._fail(gate, "ZDR_CONTRACT", "ZDR is enabled but no contract/config ID is provided.", "Attach approved legal/technical ZDR evidence.")
        if self.manifest.outbound_pii_leak_count > 0:
            self._fail(gate, "PII_LEAK", "Outbound PII leak detected in canary/shadow traffic.", "Trigger kill switch, preserve evidence, and complete incident review.")

        return GateResult(gate=gate, passed=len(self.failures) == before, failures=self.failures[before:])

    def validate_performance_resiliency(self) -> GateResult:
        gate = "GATE_2_PERFORMANCE_RESILIENCY"
        before = len(self.failures)

        sla_ceiling = 12.0 if self.manifest.workflow_risk_tier in {"HIGH", "CRITICAL"} else 15.0
        if self.manifest.latency_timeout_seconds > sla_ceiling:
            self._fail(gate, "TIMEOUT_CONFIG", f"Timeout {self.manifest.latency_timeout_seconds}s exceeds SLA ceiling {sla_ceiling}s.", "Lower timeout or route long-running workflow to async graph.")
        if self.manifest.p99_latency_seconds > sla_ceiling:
            self._fail(gate, "P99_LATENCY", f"P99 latency {self.manifest.p99_latency_seconds}s exceeds SLA ceiling {sla_ceiling}s.", "Optimize retrieval/model/tool latency before promotion.")
        if self.manifest.timeout_rate_percent > 2.0:
            self._fail(gate, "TIMEOUT_RATE", f"Timeout rate {self.manifest.timeout_rate_percent}% exceeds 2% threshold.", "Investigate model, retrieval, and tool latency; block release.")
        if not self.manifest.fallback_paths_configured:
            self._fail(gate, "FALLBACK_PATHS", "Fallback paths are not configured.", "Define fallback matrix for every tool.")
        if not self.manifest.fail_secure_enabled:
            self._fail(gate, "FAIL_SECURE", "Fail-secure mode is disabled.", "Enable session lock, token revocation, rollback, and memory clearing.")
        if not self.manifest.circuit_breaker_enabled:
            self._fail(gate, "CIRCUIT_BREAKER", "Circuit breaker is disabled.", "Enable loop and repeated-failure circuit breaker.")

        return GateResult(gate=gate, passed=len(self.failures) == before, failures=self.failures[before:])

    def validate_auditability_governance(self) -> GateResult:
        gate = "GATE_3_AUDITABILITY_GOVERNANCE"
        before = len(self.failures)

        if not self.manifest.mrm_id.startswith("MRM-"):
            self._fail(gate, "MRM_ID", "Missing or invalid MRM identifier.", "Register the agent/system in model inventory and attach MRM ID.")
        if not self.manifest.model_registry_id:
            self._fail(gate, "MODEL_REGISTRY", "Missing model registry ID.", "Attach approved model registry reference.")
        if not self.manifest.prompt_version:
            self._fail(gate, "PROMPT_VERSION", "Missing prompt version.", "Version prompt as deployment artifact.")
        if not self.manifest.evaluation_scorecard_uri:
            self._fail(gate, "EVAL_SCORECARD", "Missing evaluation scorecard URI.", "Attach regression, red-team, and fairness scorecard.")
        if not self.manifest.worm_trace_enabled:
            self._fail(gate, "WORM_TRACE", "WORM trace logging is disabled.", "Enable immutable trace logging for regulated workflows.")
        if not self.manifest.trace_signature_enabled:
            self._fail(gate, "TRACE_SIGNATURE", "Trace signing is disabled.", "Enable cryptographic signing for trace integrity.")
        if self.manifest.trace_completeness_percent < 100.0 and self.manifest.workflow_risk_tier in {"HIGH", "CRITICAL"}:
            self._fail(gate, "TRACE_COMPLETENESS", f"Trace completeness {self.manifest.trace_completeness_percent}% is below required 100%.", "Fix missing trace fields before release.")
        if not self.manifest.material_change_review_complete:
            self._fail(gate, "MATERIAL_CHANGE", "Material-change review is incomplete.", "Complete review for prompt/model/tool/schema/ontology changes.")

        return GateResult(gate=gate, passed=len(self.failures) == before, failures=self.failures[before:])

    def validate_continuity_rollback(self) -> GateResult:
        gate = "GATE_4_CONTINUITY_ROLLBACK"
        before = len(self.failures)

        if not self.manifest.rollback_script_configured:
            self._fail(gate, "ROLLBACK_SCRIPT", "Rollback script is not configured.", "Add one-click rollback automation.")
        if not self.manifest.last_rollback_test_passed:
            self._fail(gate, "ROLLBACK_TEST", "Last rollback test did not pass.", "Run and pass rollback drill before promotion.")
        if not self.manifest.kill_switch_enabled:
            self._fail(gate, "KILL_SWITCH", "Kill switch is disabled.", "Enable agent-class and session-level kill switch.")
        if not self.manifest.soc_escalation_configured:
            self._fail(gate, "SOC_ESCALATION", "SOC escalation is not configured.", "Configure SEV-based alert routing.")
        if not self.manifest.runbook_uri:
            self._fail(gate, "RUNBOOK", "Runbook URI is missing.", "Attach operator runbook and escalation playbook.")

        return GateResult(gate=gate, passed=len(self.failures) == before, failures=self.failures[before:])

    def validate_vendor_risk(self) -> GateResult:
        gate = "GATE_5_VENDOR_THIRD_PARTY_MODEL_RISK"
        before = len(self.failures)
        vr: Dict[str, Any] = self.manifest.vendor_risk or {}
        tier = self.manifest.workflow_risk_tier  # LOW, MEDIUM, HIGH, CRITICAL

        # Control 1: Model version must be explicitly pinned
        if not vr.get("model_version_pinned", False):
            self._fail(gate, "MODEL_VERSION_PINNED",
                       "Production deployment does not use a pinned model version.",
                       "Set a specific immutable model identifier (e.g. 'claude-sonnet-4-6') in the deployment manifest. "
                       "Floating aliases such as 'latest' are not permitted.")
        pinned_id: str = vr.get("pinned_model_id", "")
        if pinned_id.lower().endswith("latest") or pinned_id == "":
            self._fail(gate, "MODEL_VERSION_ALIAS",
                       f"Model identifier '{pinned_id}' is a floating alias or empty.",
                       "Replace with a specific, dated model version string.")

        # Control 2: Zero data retention — written confirmation required
        if not vr.get("zero_data_retention_confirmed", False):
            self._fail(gate, "ZERO_DATA_RETENTION",
                       "Zero data retention has not been confirmed by the foundation model provider.",
                       "Obtain written contract confirmation and set zero_data_retention_confirmed=true. "
                       "Record the contract clause reference in zdr_contract_clause_ref.")
        if vr.get("zero_data_retention_confirmed", False) and not vr.get("zdr_contract_clause_ref", ""):
            self._fail(gate, "ZDR_CONTRACT_REF",
                       "Zero data retention is marked confirmed but no contract clause reference is provided.",
                       "Add the contract clause or data processing addendum reference to zdr_contract_clause_ref.")

        # Control 3: Model change notification clause in vendor contract
        if not vr.get("change_notification_contract", False):
            severity = Severity.BLOCKER if tier in {"HIGH", "CRITICAL"} else Severity.WARNING
            self._fail(gate, "CHANGE_NOTIFICATION_CONTRACT",
                       "Vendor contract does not include a model-change notification obligation.",
                       "Require minimum 30-day notice for minor version updates and 90-day notice for major changes "
                       "as a contract term before production promotion of Tier 4-5 systems.",
                       severity=severity)

        # Control 4: Behavioral baseline must be stored before production
        if not vr.get("behavioral_baseline_uri", ""):
            self._fail(gate, "BEHAVIORAL_BASELINE",
                       "No behavioral evaluation baseline has been stored for the pinned model version.",
                       "Run the evaluation suite against the pinned model and store the results in the model registry. "
                       "Populate behavioral_baseline_uri with the registry URI.")

        # Control 5: Fallback model validation
        if not vr.get("fallback_model_validated", False):
            severity = Severity.BLOCKER if tier in {"HIGH", "CRITICAL"} else Severity.WARNING
            self._fail(gate, "FALLBACK_MODEL_VALIDATED",
                       "A validated fallback model has not been confirmed for this deployment.",
                       "Validate a secondary model (self-hosted or alternative vendor) against the same evaluation suite "
                       "and test the failover procedure in staging.",
                       severity=severity)
        if vr.get("fallback_model_validated", False) and not vr.get("fallback_failover_tested", False):
            self._fail(gate, "FALLBACK_FAILOVER_TESTED",
                       "Fallback model is validated but failover procedure has not been tested in staging.",
                       "Execute and document a failover drill in the staging environment.")

        # Control 6: DORA ICT register (EU-regulated entities)
        # Treat presence of dora_ict_register_entry key as indicator that EU DORA applies
        if "dora_ict_register_entry" in vr:
            if not vr.get("dora_ict_register_entry", False):
                self._fail(gate, "DORA_ICT_REGISTER",
                           "Foundation model provider is not documented in the ICT third-party register.",
                           "Add the provider as an ICT third-party dependency and complete concentration risk assessment.")
            if not vr.get("dora_concentration_risk_assessed", False):
                self._fail(gate, "DORA_CONCENTRATION_RISK",
                           "DORA concentration risk assessment has not been completed for this provider.",
                           "Complete and document concentration risk assessment; provide mitigation plan if provider is critical.")

        return GateResult(gate=gate, passed=len(self.failures) == before, failures=self.failures[before:])

    def evaluate_rollback_triggers(self) -> GateResult:
        gate = "ROLLBACK_TRIGGER_EVALUATION"
        before = len(self.failures)

        if self.manifest.consecutive_timeouts_10m >= 5:
            self._fail(gate, "CONSECUTIVE_TIMEOUTS", "Five or more consecutive timeouts detected in 10 minutes.", "Rollback canary or pause affected workflow.")
        if self.manifest.circuit_breaker_rate_percent_15m > 1.0:
            self._fail(gate, "CIRCUIT_BREAKER_RATE", "Circuit breaker rate exceeds 1% over 15 minutes.", "Rollback release and open SEV-2 review.")
        if self.manifest.semantic_drift_max > 0.60:
            self._fail(gate, "SEMANTIC_DRIFT_MAX", "Severe semantic drift detected.", "Pause agent class and route traffic to human fallback.")
        if self.manifest.semantic_drift_rate_over_035_percent > 5.0:
            self._fail(gate, "SEMANTIC_DRIFT_RATE", "Material semantic drift rate exceeds 5% of sessions.", "Rollback or force shadow mode pending analysis.")
        if self.manifest.policy_block_rate_multiplier > 3.0:
            self._fail(gate, "POLICY_SPIKE", "Policy block rate is more than 3x baseline.", "Rollback or investigate policy/prompt/model change.")
        if self.manifest.state_changing_schema_failure_rate_percent > 0.5:
            self._fail(gate, "SCHEMA_FAILURE_RATE", "State-changing schema failure rate exceeds 0.5%.", "Freeze tool execution and roll back release.")
        if self.manifest.money_movement_anomaly_count > 0:
            self._fail(gate, "MONEY_MOVEMENT_ANOMALY", "Money movement anomaly detected.", "Immediate kill switch, rollback, evidence preservation, and SOC escalation.")

        return GateResult(gate=gate, passed=len(self.failures) == before, failures=self.failures[before:])

    def run_all(self) -> Dict[str, Any]:
        gate_results = [
            self.validate_data_privacy_security(),
            self.validate_performance_resiliency(),
            self.validate_auditability_governance(),
            self.validate_continuity_rollback(),
            self.validate_vendor_risk(),
            self.evaluate_rollback_triggers(),
        ]

        blockers = [failure for failure in self.failures if failure.severity == Severity.BLOCKER]
        authorized = len(blockers) == 0

        return {
            "agent_id": self.manifest.agent_id,
            "version_tag": self.manifest.version_tag,
            "environment": self.manifest.environment,
            "promotion_authorized": authorized,
            "status_code": "PASS_AUTHORIZED_FOR_PRODUCTION" if authorized else "FAIL_REJECTED_BY_PRODUCTION_FIREWALL",
            "gate_results": [
                {
                    "gate": result.gate,
                    "passed": result.passed,
                    "failures": [asdict(failure) for failure in result.failures],
                }
                for result in gate_results
            ],
            "failure_count": len(self.failures),
            "blocker_count": len(blockers),
        }


def load_manifest_from_json(path: str) -> DeploymentManifest:
    with open(path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return DeploymentManifest(**payload)


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python production_readiness_validator.py manifest.json")
        return 2

    manifest = load_manifest_from_json(sys.argv[1])
    report = ProductionReadinessValidator(manifest).run_all()
    print(json.dumps(report, indent=2))

    return 0 if report["promotion_authorized"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

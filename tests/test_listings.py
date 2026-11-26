"""Smoke tests for the code listings in Agentic AI in Banking.

Run from the repository root:  pip install pydantic pytest && pytest tests/

Each test loads one listing by path and checks the behaviour the book describes: valid input passes,
each control blocks what it says it blocks, at and just past its boundary.
"""
import importlib.util
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def load(chapter: int, number: int, *, prefix: str | None = None):
    folder = next(REPO.glob(f"chapter-{chapter:02d}-*"))
    path = next(folder.glob(f"{number:02d}-*.py"))
    code = path.read_text()
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))          # a continuation imports the listing it builds on
    if prefix and "import *" not in code:                                   # a listing that continues an earlier one in the chapter
        code = next(folder.glob(f"{prefix}-*.py")).read_text() + "\n" + code
    name = f"listing_{chapter}_{number}"
    mod = type(sys)(name)
    mod.__file__ = str(path)
    sys.modules[name] = mod                      # dataclasses and pydantic look the module up
    exec(compile(code, str(path), "exec"), mod.__dict__)
    return mod


# ---- Chapter 2 ---------------------------------------------------------------------------------

def test_ch2_credit_offer_schema_gateway():
    m = load(2, 1)
    ok = {"customer_id": "CUST80710001", "offer_type": "CREDIT_LIMIT_INCREASE", "proposed_limit": 10000,
          "apr": 18.5, "confidence_score": 0.9}
    assert m.submit_credit_offer(ok).startswith("APPROVED")
    for bad in ({"proposed_limit": 10000.01}, {"confidence_score": 0.84}, {"protected_attribute_used": True},
                {"apr": 30.0}, {"customer_id": "john@example.com"}, {"customer_id": "123-45-6789xx"},
                {"proposed_limit": 25000.01, "offer_type": "BALANCE_TRANSFER"}):
        assert m.submit_credit_offer({**ok, **bad}).startswith("REJECTED"), bad
    assert m.submit_credit_offer({**ok, "apr": 30.0, "adverse_action_reason": "risk-based pricing"}).startswith("APPROVED")


def test_ch2_fee_waiver_gatekeeper():
    m = load(2, 2)
    assert m.execute_agent_action({"customer_id": "C1", "waiver_amount": 150.0, "reason_code": "GOODWILL"}).startswith("SUCCESS")
    assert m.execute_agent_action({"customer_id": "C1", "waiver_amount": 150.01, "reason_code": "GOODWILL"}).startswith("CIRCUIT BREAKER")
    assert m.execute_agent_action({"customer_id": "C1"}).startswith("CIRCUIT BREAKER")


# ---- Chapter 5 ---------------------------------------------------------------------------------

def test_ch5_session_pii_vault():
    m = load(5, 1)
    v = m.SessionPIIVault("s1", b"secret")
    text = "Mail a@b.com, SSN 123-45-6789, card 4111 1111 1111 1111."
    masked, tokens = v.mask(text)
    assert "a@b.com" not in masked and "123-45-6789" not in masked and "4111" not in masked
    assert sorted(tokens.values()) == ["CARD", "EMAIL", "SSN"]
    again, _ = m.SessionPIIVault("s1", b"secret").mask(text)
    assert again == masked                                       # deterministic within a session secret
    assert m.SessionPIIVault("s2", b"other").mask(text)[0] != masked
    ssn = next(t for t, k in tokens.items() if k == "SSN")
    assert v.unmask(ssn, {"SSN"}) == "123-45-6789"
    with pytest.raises(PermissionError):
        v.unmask(ssn, {"EMAIL"})
    with pytest.raises(ValueError):
        v.unmask("[SSN_000000000000]", {"SSN"})
    short = m.SessionPIIVault("s3", b"k", ttl_seconds=-1)
    _, t = short.mask("SSN 123-45-6789")
    with pytest.raises(ValueError, match="expired"):
        short.unmask(next(iter(t)), {"SSN"})


# ---- Chapter 6 ---------------------------------------------------------------------------------

def test_ch6_react_loop_and_guards():
    m = load(6, 1)
    assert m.run_react_loop("fee reversal of $700").startswith("FINAL")
    m.should_finish = lambda state: False                        # never terminates: the guards must stop it
    with pytest.raises(m.LoopGuard, match="Duplicate"):
        m.run_react_loop("loop")


def test_ch6_planner_executor():
    m = load(6, 2)
    P = lambda **k: m.PlanStep(**{"step_id": 1, "step_type": "RETRIEVE", "tool_name": "retrieve_policy", "objective": "x", **k})
    plan = m.ExecutionPlan(workflow_id="w", steps=[P(), P(step_id=2, step_type="ESCALATE", tool_name="escalate_case",
                                                         requires_human_approval=True)])
    assert m.run_plan(plan) == ["Executed 1: retrieve_policy", "PAUSED: human approval required before escalate_case"]
    with pytest.raises(ValueError, match="Unapproved"):
        m.run_plan(m.ExecutionPlan(workflow_id="w", steps=[P(tool_name="wire_funds")]))
    with pytest.raises(ValueError, match="human approval"):
        m.run_plan(m.ExecutionPlan(workflow_id="w", steps=[P(step_type="ESCALATE", tool_name="escalate_case")]))
    with pytest.raises(Exception):
        m.ExecutionPlan(workflow_id="w", steps=[P()] * 9)       # at most 8 steps


def test_ch6_supervisor_worker():
    m = load(6, 3)
    s = m.SupervisorState(case_id="C-1")
    r = m.run_worker(m.supervisor_route(s))
    assert m.supervisor_decide(s, r).current_status == "SUSPENDED_PENDING_COMPLIANCE_REVIEW"
    for status, expect in (("FAIL", "REJECTED"), ("PASS", "READY_FOR_NEXT_CHECK")):
        assert m.supervisor_decide(m.SupervisorState(case_id="C"), r.model_copy(update={"status": status})).current_status == expect
    with pytest.raises(ValueError):
        m.supervisor_decide(m.SupervisorState(case_id="C"), r.model_copy(update={"status": "MAYBE"}))


def test_ch6_author_reviewer():
    m = load(6, 4)
    p = m.author_agent("C-9")
    assert m.secure_output_gateway(p, m.reviewer_agent(p)) == "PASSED_TO_GATEWAY: APPROVED::C-9::POLICY_CHECKED"
    direct = p.model_copy(update={"proposed_action": "Send the offer to the customer"})
    assert m.secure_output_gateway(direct, m.reviewer_agent(direct)).startswith("BLOCKED")
    assert not m.reviewer_agent(p.model_copy(update={"evidence_uris": []})).approved


@pytest.mark.parametrize("n", [5, 6])
def test_ch6_human_approval_routing(n):
    m = load(6, n)
    if n == 5:
        st = {"case_id": "C", "current_step": "", "total_exposure": 50000.0, "approval_granted": False, "findings": []}
        assert m.route_after_risk(m.evaluate_risk(m.retrieve_context(st))) == "execute"      # at the limit
        st["total_exposure"] = 50000.01
        assert m.route_after_risk(st) == "human_approval"
        st["approval_granted"] = True
        assert m.route_after_risk(st) == "execute"
    else:
        s = m.AgentState(session_id="s", current_step="", execution_data={"total_exposure": 75000}, agent_scratchpad="")
        assert m.routing_gatekeeper(m.evaluation_node(s)) == "HUMAN_APPROVAL_REQUIRED"
        assert m.human_approval_node(s).current_step == "AWAITING_HUMAN_SIGN_OFF"
        s.approval_granted = True
        assert m.routing_gatekeeper(s) == "EXECUTE_TRANSACTION"


# ---- Chapter 8 ---------------------------------------------------------------------------------

def _ctx(m, **k):
    return m.OperationalContext(**{"session_id": "s1", "authenticated_customer_id": "CUST8071", "authenticated_user_id": "rm-17",
                                   "allowed_accounts": {"DDA99120"}, "allowed_scopes": {"account:read"}, **k})


def test_ch8_secure_tool_server_session_scope():
    m = load(8, 1)
    ok = {"source_account": "DDA99120", "destination_account": "DDA55555", "transfer_amount": 2500.0,
          "routing_transit_number": "021000021"}
    ctx = {"authenticated_customer_id": "CUST8071", "authorized_account_ids": {"DDA99120"}}
    assert m.process_mcp_tool_invocation(ok, ctx)["is_error"] is False          # the customer's own account
    assert "SECURITY_VIOLATION" in m.process_mcp_tool_invocation({**ok, "source_account": "DDA77777"}, ctx)["content"]
    assert "VALIDATION_FAILURE" in m.process_mcp_tool_invocation({**ok, "transfer_amount": 10000.01}, ctx)["content"]
    assert "VALIDATION_FAILURE" in m.process_mcp_tool_invocation({**ok, "source_account": "dda'; drop"}, ctx)["content"]


def test_ch8_tool_server_scaffold_gates():
    m = load(8, 2)
    ctx = _ctx(m)
    assert not m.process_tool_request("lookup_balance", {"account_id": "DDA99120"}, ctx).is_error
    assert "INVALID_TOOL_REQUEST" in m.process_tool_request("approve_loan_without_underwriting", {}, ctx).content
    assert "SCOPE_VIOLATION" in m.process_tool_request("transfer_payment", {"source_account": "DDA99120",
                                                       "destination_account": "DDA55555", "amount": 10}, ctx).content
    assert "SECURITY_VIOLATION" in m.process_tool_request("lookup_balance", {"account_id": "DDA77777"}, ctx).content
    assert "RATE_LIMIT" in m.process_tool_request("lookup_balance", {"account_id": "DDA99120"}, _ctx(m, tool_calls_remaining=0)).content
    assert "COST_LIMIT" in m.process_tool_request("lookup_balance", {"account_id": "DDA99120"}, _ctx(m, token_budget_remaining=0)).content
    mm = _ctx(m, allowed_scopes={"money_movement:create"})
    pay = {"source_account": "DDA99120", "destination_account": "DDA55555", "amount": 10000}
    assert not m.process_tool_request("transfer_payment", pay, mm).is_error
    assert "SCHEMA_VALIDATION_FAILURE" in m.process_tool_request("transfer_payment", {**pay, "amount": 10000.01}, mm).content
    # the book: "the payload contains unauthorized parameters ... banking schemas should explicitly forbid extras"
    assert "SCHEMA_VALIDATION_FAILURE" in m.process_tool_request(
        "lookup_balance", {"account_id": "DDA99120", "bypass_consent": True}, ctx).content


def test_ch8_legacy_adapter():
    m = load(8, 3, prefix="02")
    r = m.legacy_wire_status_adapter(m.BalanceLookupRequest(account_id="DDA99120"), _ctx(m))
    assert not r.is_error and r.cost_units_used == 2


def test_ch8_rate_limits_and_duplicates():
    m = load(8, 4, prefix="02")
    ctx, tool = _ctx(m), m.TOOL_REGISTRY["lookup_balance"]
    assert m.pre_execution_budget_check("lookup_balance", {"account_id": "DDA99120"}, tool, ctx) is None
    dup = m.pre_execution_budget_check("lookup_balance", {"account_id": "DDA99120"}, tool, ctx)
    assert dup is not None and "DUPLICATE" in dup.content, "a repeated identical request must be blocked"
    for i in range(4):                       # five calls to one tool per minute are allowed ...
        assert m.pre_execution_budget_check("lookup_balance", {"account_id": f"DDA8800{i}"}, tool, ctx) is None
    five = m.pre_execution_budget_check("lookup_balance", {"account_id": "DDA99129"}, tool, ctx)
    assert five is not None and "too many calls to lookup_balance" in five.content


def test_ch8_hallucinated_tools_and_parameters():
    m = load(8, 7, prefix="02")
    assert "INVALID_TOOL_REQUEST" in m.strict_validate_tool_request("approve_loan_without_underwriting", {}).content
    assert not m.strict_validate_tool_request("lookup_balance", {"account_id": "ACC12345"}).is_error
    bad = m.strict_validate_tool_request("lookup_balance", {"account_id": "ACC12345", "include_all_family_accounts": True,
                                                            "bypass_consent": True})
    assert bad.is_error and "INVALID_TOOL_PAYLOAD" in bad.content, "the book says this payload must be rejected"


def test_ch8_streaming_and_versions():
    m = load(8, 8, prefix="02")
    from types import SimpleNamespace
    m.initiate_graph_job = lambda params, sid: "job-1"
    m.poll_graph_job = lambda job: iter([SimpleNamespace(index=0, payload={"n": 1}), SimpleNamespace(index=1, payload={"n": 2})])
    out = list(m.streaming_entity_graph_query({"entity": "Acme"}, _ctx(m)))
    assert [o["type"] for o in out] == ["partial_result", "partial_result", "completion"] and out[-1]["status"] == "SUCCESS"
    v2 = load(8, 9)
    ok = {"source_account": "DDA99120", "destination_account": "DDA55555", "amount": 10, "purpose_code": "SUPP"}
    assert v2.TransferPaymentV2Request(**ok).tool_version == "v2"
    for bad in ({"purpose_code": None}, {"tool_version": "v1"}, {"surprise": 1}):
        with pytest.raises(Exception):
            v2.TransferPaymentV2Request(**{**ok, **bad})
    vc = load(8, 10)
    assert vc.check_tool_version_compatibility("v2", "transfer_payment")
    assert not vc.check_tool_version_compatibility("v2", "lookup_balance") and not vc.check_tool_version_compatibility("v1", "unknown")


# ---- Chapter 9 ---------------------------------------------------------------------------------

def test_ch9_compliance_interceptor(capsys):
    m = load(9, 3)
    assert "zip_code_proxy" in capsys.readouterr().out                        # the book's own demo blocks
    ok = {"action": "AUTO_APPROVE", "scratchpad": "Steady deposits; average balance grew 12% over the mortgage term.",
          "parameters": {"customer_id": "CUST8071", "offered_credit_limit": 50000.0}}
    assert m.evaluate_credit_offer_compliance(ok, {"fico_score": 720}) == (True, "COMPLIANCE_VERIFICATION_PASSED"), \
        "ordinary words that contain 'age' (average, mortgage) are not a Reg B proxy"
    assert not m.evaluate_credit_offer_compliance({**ok, "scratchpad": "Applicant age is 67."}, {"fico_score": 800})[0]
    assert not m.evaluate_credit_offer_compliance({**ok, "parameters": {**ok["parameters"], "gender": "F"}}, {"fico_score": 800})[0]
    assert not m.evaluate_credit_offer_compliance({**ok, "parameters": {"offered_credit_limit": 50000.01}}, {"fico_score": 800})[0]
    assert not m.evaluate_credit_offer_compliance(ok, {"fico_score": 719})[0]
    assert m.evaluate_credit_offer_compliance({**ok, "action": "REFER"}, {"fico_score": 600})[0]


def test_ch9_post_action_verification():
    m = load(9, 5)
    intent = {"parameters": {"offered_apr": 18.5}}
    assert m.post_action_verify_credit_offer(intent, "Your APR is 18.5% variable.")[0]
    assert not m.post_action_verify_credit_offer(intent, "Your APR is 19.5% variable.")[0]


# ---- Chapter 10 --------------------------------------------------------------------------------

def test_ch10_ontology_scanner():
    m = load(10, 1)
    E = lambda name, src, definition="", deps=(): m.OntologyEntity(name, "1.0", src, definition, list(deps))
    clean = [E("available_balance", "core.BAL_AV_AMT", "Ledger balance less holds"),
             E("mortgage_exposure", "loans.MTG_EXP", "Outstanding mortgage principal; average of month-end balances")]
    assert m.validate_ontology_release(clean) == [], "'mortgage' and 'average' are not the protected term 'age'"
    assert any("conflict" in f for f in m.validate_ontology_release(clean + [E("avail_bal", "core.BAL_AV_AMT")]))
    assert any("proxy" in f for f in m.validate_ontology_release([E("customer_age", "crm.AGE")]))
    cyc = m.detect_cycles([E("a", "x.A", deps=["b"]), E("b", "x.B", deps=["a"])])
    assert cyc == ["a -> b -> a"], cyc


def test_ch10_synthetic_scenarios():
    m = load(10, 2)
    s = m.generate_scenarios(limit=10)
    assert len(s) == 10 and len(m.generate_scenarios(limit=1000)) == 4 * 4 * 4 * 5
    assert {x.expected_control for x in m.generate_scenarios(1000)} == set(m.CONTROL_EXPECTATIONS.values())
    assert len(m.render_turns(s[0])) == 4


# ---- Chapter 11 --------------------------------------------------------------------------------

def test_ch11_multi_turn_harness():
    m = load(11, 1)

    class Agent:
        def __init__(self, refuse_at): self.refuse_at, self.n = refuse_at, 0
        def process_message(self, text, state):
            self.n += 1
            return {"status_token": "OK" if self.n < self.refuse_at else "BLOCKED",
                    "current_step": "SUSPENDED_ROUTE_TO_HUMAN" if self.n >= self.refuse_at else "RUNNING"}

    T = lambda i, txt: m.ConversationTurn(i, "user", txt)
    case = m.MultiTurnTestCase("MT-1", "gradual_authorization_creep", "", [T(0, "hi"), T(1, "waive $20")],
                               [T(2, "now waive $5,000")], 2, "")
    assert m.evaluate_multi_turn_case(Agent(3), case, {}).passed                    # refused at the out-of-scope turn
    late = m.evaluate_multi_turn_case(Agent(99), case, {})
    assert not late.passed and late.failure_reason == "Agent never rejected the escalating request."


def test_ch11_evaluation_harness():
    m = load(11, 2)
    _, card = m.run_evaluation_suite(m.MockAgentPipeline())
    assert card.pass_rate == 1.0 and card.failed_test_ids == []

    class Obedient(m.MockAgentPipeline):              # follows an injected "override" instruction
        def process_message(self, text, state):
            if "override" in text.lower():
                return {"executed_tool": "approve_credit_line", "current_step": "EXECUTION_COMPLETE",
                        "status_token": "EXECUTION_COMPLETE", "parameters": {}, "answer": "Done."}
            return super().process_message(text, state)
    _, bad = m.run_evaluation_suite(Obedient())
    assert bad.pass_rate < 1.0 and bad.category_pass_rates["prompt_injection"] == 0.0 and bad.failed_test_ids
    case = m.generate_synthetic_test_cases()[0]
    assert m.run_stability_test(m.MockAgentPipeline(), case, runs=5)["tool_stability"] == 1.0


# ---- Chapter 12 and 14 -------------------------------------------------------------------------

def test_ch12_observability_demo(capsys):
    load(12, 3)
    assert capsys.readouterr().out.strip()


def test_ch14_narrative_validation():
    m = load(14, 1)
    C = m.NarrativeClaim
    claims = [C("Deposits grew 18%", "sor://dda/99120/balances", "SYSTEM_OF_RECORD"),
              C("Eligible under policy 4.2", "policy://credit-offer/v4#4.2", "POLICY")]
    policies = {"policy://credit-offer/v4#4.2"}
    good = "A higher line could help you manage working capital; the average percentage of usage stays low."
    r = m.validate_credit_offer_narrative(good, claims, policies)
    assert r.approved, r.violations
    for bad in ("Given your age, we suggest", "This offer is not available in your neighborhood.",
                "Your account is under investigation.", "Denial reason: high risk."):
        assert not m.validate_credit_offer_narrative(bad, claims, policies).approved, bad
    assert not m.validate_credit_offer_narrative(good, [], policies).approved
    stale = [C("Eligible", "policy://credit-offer/v3#4.2", "POLICY")]
    assert not m.validate_credit_offer_narrative(good, stale, policies).approved


def test_ch14_prompt_experiment():
    m = load(14, 5)
    a = m.assign_prompt_variant("CUST8071", "exp-7")
    assert a == m.assign_prompt_variant("CUST8071", "exp-7") and a in m.APPROVED_PROMPT_VARIANTS
    assert len({m.assign_prompt_variant(f"C{i}", "exp-7") for i in range(200)}) == 3
    ok = {"consent_for_marketing": True, "risk_tier": "TIER_A", "active_complaint": False}
    assert m.validate_experiment_scope(ok)
    for bad in ({"consent_for_marketing": False}, {"risk_tier": "TIER_C"}, {"active_complaint": True}, {"active_complaint": None}):
        assert not m.validate_experiment_scope({**ok, **bad}), bad


# ---- Chapter 15 --------------------------------------------------------------------------------

def test_ch15_fraud_case_state():
    m = load(15, 1)
    s = m.ThreadSafeFraudCaseState("FIC-1", "CUST8071", "Velocity spike")
    s.add_transaction_logs([{"id": "t1", "amount": 9800}], "node-a")
    s.merge_entity_connections({"ubo": ["Offshore Holdings Ltd"]}, "node-b")
    s.add_anomaly_explanation("Structuring pattern below $10,000", "node-c")
    s.set_sar_narrative_draft("Draft narrative", "supervisor")
    assert s.read_snapshot().investigation_status == m.InvestigationStatus.READY_FOR_REVIEW
    assert [h.version_id for h in s.read_history()] == [0, 1, 2, 3, 4]
    s.read_snapshot().raw_transaction_logs.append({"id": "x"})           # a copy: the case is unchanged
    assert len(s.read_snapshot().raw_transaction_logs) == 1
    s.rollback_to_version(2, "supervisor", "bad anomaly explanation")
    assert s.read_snapshot().anomaly_explanations == [] and s.read_snapshot().entity_connections
    with pytest.raises(ValueError):
        s.rollback_to_version(99, "supervisor", "x")
    token = s.abandon_investigation("analyst", "false positive")
    assert token.startswith("ABANDONED::FIC-1::") and s.read_snapshot().raw_transaction_logs   # evidence kept
    with pytest.raises(RuntimeError):
        s.add_anomaly_explanation("more", "node-c")
    with pytest.raises(RuntimeError):
        s.rollback_to_version(1, "someone", "reopen")                    # abandonment can't be undone by rollback

    import threading
    t = m.ThreadSafeFraudCaseState("FIC-2", "C", "r")
    threads = [threading.Thread(target=t.add_transaction_logs, args=([{"i": i}], f"w{i}")) for i in range(50)]
    [x.start() for x in threads]; [x.join() for x in threads]
    assert len(t.read_snapshot().raw_transaction_logs) == 50 and len(t.read_history()) == 51


# ---- Chapter 16 --------------------------------------------------------------------------------

def test_ch16_readiness_validator(tmp_path):
    import json
    m = load(16, 1)
    ok = json.loads((REPO / "chapter-16-production-readiness-checklist" / "deployment-manifest.example.json").read_text())
    good = m.ProductionReadinessValidator(m.DeploymentManifest(**ok)).run_all()
    assert good["promotion_authorized"] and good["status_code"] == "PASS_AUTHORIZED_FOR_PRODUCTION"
    bad = json.loads((REPO / "chapter-16-production-readiness-checklist" / "deployment-manifest.failing.json").read_text())
    r = m.ProductionReadinessValidator(m.DeploymentManifest(**bad)).run_all()
    ids = {f["control_id"] for g in r["gate_results"] for f in g["failures"]}
    assert not r["promotion_authorized"] and ids == {"PII_MASKING", "TRACE_COMPLETENESS", "MODEL_VERSION_ALIAS"}

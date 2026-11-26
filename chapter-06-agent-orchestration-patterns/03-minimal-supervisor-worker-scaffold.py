# Agentic AI in Banking, Chapter 6: Agent Orchestration Patterns
# Section: Minimal Supervisor-Worker Scaffold
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Minimal supervisor-worker scaffold using typed task and result contracts.

from enum import Enum
from pydantic import BaseModel
from typing import Optional

class WorkerName(str, Enum):
    KYC = "KYC"
    CREDIT = "CREDIT"
    FRAUD = "FRAUD"

class WorkerTask(BaseModel):
    worker: WorkerName
    case_id: str
    objective: str

class WorkerResult(BaseModel):
    worker: WorkerName
    case_id: str
    status: str  # PASS, FAIL, ESCALATE
    finding: str
    evidence_uri: Optional[str] = None

class SupervisorState(BaseModel):
    case_id: str
    current_status: str = "OPEN"
    last_result: Optional[WorkerResult] = None

def run_worker(task: WorkerTask) -> WorkerResult:
    if task.worker == WorkerName.KYC:
        return WorkerResult(
            worker=WorkerName.KYC,
            case_id=task.case_id,
            status="ESCALATE",
            finding="Ownership chain contains unresolved trust structure.",
            evidence_uri="evidence://kyc/case-123"
        )
    raise ValueError("Unsupported worker")

def supervisor_route(state: SupervisorState) -> WorkerTask:
    return WorkerTask(worker=WorkerName.KYC, case_id=state.case_id, objective="Verify UBO ownership chain")

def supervisor_decide(state: SupervisorState, result: WorkerResult) -> SupervisorState:
    state.last_result = result
    if result.status == "ESCALATE":
        state.current_status = "SUSPENDED_PENDING_COMPLIANCE_REVIEW"
    elif result.status == "FAIL":
        state.current_status = "REJECTED"
    elif result.status == "PASS":
        state.current_status = "READY_FOR_NEXT_CHECK"
    else:
        raise ValueError("Unknown worker status")
    return state

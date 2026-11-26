# Agentic AI in Banking, Chapter 6: Agent Orchestration Patterns
# Section: 2. The Human-in-the-Loop Interrupt Pattern
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Conceptual implementation of a persistent, state-hydrated execution graph with an explicit Human-in-the-Loop checkpoint
from typing import Dict, Any, Literal
from pydantic import BaseModel

class AgentState(BaseModel):
    session_id: str
    current_step: str
    execution_data: Dict[str, Any]
    approval_granted: bool = False
    agent_scratchpad: str

def evaluation_node(state: AgentState) -> AgentState:
    # Agent analyzes risk parameters and updates execution data
    calculated_exposure = state.execution_data.get("total_exposure", 0)
    state.agent_scratchpad += f"\nEvaluated exposure: ${calculated_exposure}."
    state.current_step = "CHECKPOINT_EVALUATION"
    return state

def routing_gatekeeper(state: AgentState) -> Literal["EXECUTE_TRANSACTION", "HUMAN_APPROVAL_REQUIRED"]:
    # Deterministic routing logic enforced directly on top of the stochastic agent output
    LIMIT_THRESHOLD = 50000.00
    if state.execution_data.get("total_exposure", 0) > LIMIT_THRESHOLD and not state.approval_granted:
        return "HUMAN_APPROVAL_REQUIRED"
    return "EXECUTE_TRANSACTION"

def human_approval_node(state: AgentState) -> AgentState:
    # This node yields execution. The system serializes the state to disk and waits for an external event.
    state.current_step = "AWAITING_HUMAN_SIGN_OFF"
    return state

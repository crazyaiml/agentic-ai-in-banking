# Agentic AI in Banking, Chapter 6: Agent Orchestration Patterns
# Section: Minimal ReAct Loop Scaffold with Loop Guards
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Minimal ReAct-style loop with step limits, token budget, and duplicate-action detection.
# This is framework-neutral scaffolding that can be adapted to LangChain, LangGraph, or custom orchestrators.

from dataclasses import dataclass, field
from typing import Any, Dict, List, Tuple

@dataclass
class ToolCall:
    name: str
    args: Dict[str, Any]

@dataclass
class ReActState:
    goal: str
    observations: List[str] = field(default_factory=list)
    tool_history: List[Tuple[str, str]] = field(default_factory=list)
    token_budget_used: int = 0
    duplicate_count: int = 0

MAX_STEPS = 5
MAX_TOKEN_BUDGET = 6000
MAX_DUPLICATE_ACTIONS = 1
MAX_TOOL_RETRIES = 2

class LoopGuard(Exception):
    pass

def fingerprint(call: ToolCall) -> Tuple[str, str]:
    return call.name, str(sorted(call.args.items()))

def choose_next_action(state: ReActState) -> ToolCall:
    # Replace with an LLM call in a real implementation.
    # The model should return a structured tool call, not free-form text.
    return ToolCall(name="search_policy", args={"query": state.goal})

def execute_tool(call: ToolCall) -> str:
    # Replace with approved enterprise tool invocation.
    return "POLICY_RESULT: Customer fee reversals above $500 require supervisor approval."

def should_finish(state: ReActState) -> bool:
    return any("POLICY_RESULT" in observation for observation in state.observations)

def run_react_loop(goal: str) -> str:
    state = ReActState(goal=goal)
    retry_count: Dict[Tuple[str, str], int] = {}

    for step in range(MAX_STEPS):
        if state.token_budget_used > MAX_TOKEN_BUDGET:
            raise LoopGuard("Token budget exceeded. Escalating to human review.")

        action = choose_next_action(state)
        action_id = fingerprint(action)

        if action_id in state.tool_history:
            state.duplicate_count += 1
            if state.duplicate_count > MAX_DUPLICATE_ACTIONS:
                raise LoopGuard("Duplicate tool-call pattern detected. Circuit breaker tripped.")

        retry_count[action_id] = retry_count.get(action_id, 0) + 1
        if retry_count[action_id] > MAX_TOOL_RETRIES:
            raise LoopGuard("Tool retry limit exceeded. Escalating to fallback workflow.")

        observation = execute_tool(action)
        state.tool_history.append(action_id)
        state.observations.append(observation)
        state.token_budget_used += len(observation.split())

        if should_finish(state):
            return "FINAL: Supervisor approval required for fee reversal above $500."

    raise LoopGuard("Maximum ReAct steps reached without terminal state.")

# Agentic AI in Banking, Chapter 6: Agent Orchestration Patterns
# Section: Minimal Planner-Executor Scaffold
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Minimal planner-executor scaffold with immutable plan validation.

from enum import Enum
from pydantic import BaseModel, Field
from typing import List

class StepType(str, Enum):
    RETRIEVE = "RETRIEVE"
    VALIDATE = "VALIDATE"
    SUMMARIZE = "SUMMARIZE"
    ESCALATE = "ESCALATE"

class PlanStep(BaseModel):
    step_id: int
    step_type: StepType
    tool_name: str
    objective: str
    requires_human_approval: bool = False

class ExecutionPlan(BaseModel):
    workflow_id: str
    steps: List[PlanStep] = Field(..., min_length=1, max_length=8)

APPROVED_TOOLS = {"retrieve_customer_profile", "retrieve_policy", "validate_policy", "summarize_case", "escalate_case"}

def validate_plan(plan: ExecutionPlan) -> None:
    for step in plan.steps:
        if step.tool_name not in APPROVED_TOOLS:
            raise ValueError(f"Unapproved tool in plan: {step.tool_name}")
        if step.step_type == StepType.ESCALATE and not step.requires_human_approval:
            raise ValueError("Escalation steps must require human approval")

def execute_step(step: PlanStep) -> str:
    # Replace with deterministic tool dispatch.
    return f"Executed {step.step_id}: {step.tool_name}"

def run_plan(plan: ExecutionPlan) -> list[str]:
    validate_plan(plan)
    results = []

    # The plan is treated as immutable after validation.
    for step in plan.steps:
        if step.requires_human_approval:
            results.append(f"PAUSED: human approval required before {step.tool_name}")
            break
        results.append(execute_step(step))

    return results

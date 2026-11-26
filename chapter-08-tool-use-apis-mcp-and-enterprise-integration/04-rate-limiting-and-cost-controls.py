# Agentic AI in Banking, Chapter 8: Tool Use, APIs, MCP, and Enterprise Integration
# Section: Rate Limiting and Cost Controls
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

from minimal_enterprise_mcp_server_scaffold import *  # noqa: F403 (listing 02, copied as minimal_enterprise_mcp_server_scaffold.py)

# Builds on the MCP tool server scaffold above (OperationalContext, ToolDefinition, ToolResponse).
from collections import defaultdict
from time import time
from typing import Any

SESSION_TOOL_HISTORY: dict[str, list[tuple[float, str, str]]] = defaultdict(list)

def request_fingerprint(tool_name: str, payload: dict[str, Any]) -> str:
    return f"{tool_name}:{sorted(payload.items())}"

def pre_execution_budget_check(
    tool_name: str,
    payload: dict[str, Any],
    tool: ToolDefinition,
    context: OperationalContext,
) -> ToolResponse | None:
    now = time()
    history = SESSION_TOOL_HISTORY[context.session_id]
    recent_history = [(ts, t, fp) for ts, t, fp in history if now - ts < 60]
    SESSION_TOOL_HISTORY[context.session_id] = recent_history

    fingerprint = request_fingerprint(tool_name, payload)

    if len(recent_history) >= 20:
        return ToolResponse(is_error=True, content="RATE_LIMIT_EXCEEDED: too many tool calls in the last minute")

    if sum(1 for _, t, _ in recent_history if t == tool_name) >= 5:
        return ToolResponse(is_error=True, content=f"RATE_LIMIT_EXCEEDED: too many calls to {tool_name}")

    if any(fp == fingerprint for _, _, fp in recent_history):
        return ToolResponse(is_error=True, content="DUPLICATE_TOOL_REQUEST: repeated identical tool request blocked")

    if context.token_budget_remaining < tool.estimated_cost_units:
        return ToolResponse(is_error=True, content="COST_LIMIT_EXCEEDED: request exceeds remaining session budget")

    recent_history.append((now, tool_name, fingerprint))
    return None

# Agentic AI in Banking, Chapter 8: Tool Use, APIs, MCP, and Enterprise Integration
# Section: Defensive Handling of Hallucinated Tools and Parameters
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

from minimal_enterprise_mcp_server_scaffold import *  # noqa: F403 (listing 02, copied as minimal_enterprise_mcp_server_scaffold.py)

# Builds on the MCP tool server scaffold above (TOOL_REGISTRY, ToolResponse).
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError

# Every registered schema is declared this way (the scaffold's BalanceLookupRequest included),
# so the registry lookup below rejects invented parameters such as "bypass_consent".
class StrictBalanceLookupRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_id: str = Field(..., min_length=8, max_length=18)

def strict_validate_tool_request(tool_name: str, raw_payload: dict[str, Any]) -> ToolResponse:
    if tool_name not in TOOL_REGISTRY:
        return ToolResponse(
            is_error=True,
            content=f"INVALID_TOOL_REQUEST: '{tool_name}' is not in the approved tool registry"
        )

    tool = TOOL_REGISTRY[tool_name]

    try:
        validated_payload = tool.schema_model.model_validate(raw_payload)
    except ValidationError as exc:
        return ToolResponse(
            is_error=True,
            content=f"INVALID_TOOL_PAYLOAD: hallucinated, missing, or malformed parameter rejected: {exc}"
        )

    return ToolResponse(
        is_error=False,
        content=f"TOOL_REQUEST_VALIDATED: {tool_name} payload accepted for policy evaluation"
    )

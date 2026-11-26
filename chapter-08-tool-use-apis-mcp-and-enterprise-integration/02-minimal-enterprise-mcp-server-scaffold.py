# Agentic AI in Banking, Chapter 8: Tool Use, APIs, MCP, and Enterprise Integration
# Section: Minimal Enterprise MCP Server Scaffold
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Minimal enterprise MCP-style tool server scaffold.
# This demonstrates the banking control pattern: registry -> validation -> scope check -> execution.

from enum import Enum
from typing import Any, Callable, Dict, Optional
from pydantic import BaseModel, ConfigDict, Field, ValidationError

class ToolRisk(str, Enum):
    READ_ONLY = "READ_ONLY"
    CUSTOMER_IMPACTING = "CUSTOMER_IMPACTING"
    MONEY_MOVEMENT = "MONEY_MOVEMENT"

class OperationalContext(BaseModel):
    session_id: str
    authenticated_customer_id: str
    authenticated_user_id: str
    allowed_accounts: set[str]
    allowed_scopes: set[str]
    token_budget_remaining: int = 8000
    tool_calls_remaining: int = 20

class ToolResponse(BaseModel):
    is_error: bool
    content: str
    evidence_uri: Optional[str] = None
    cost_units_used: int = 0

class BalanceLookupRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")      # an invented parameter is an error, not ignored

    account_id: str = Field(..., min_length=8, max_length=18)

class PaymentTransferRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_account: str = Field(..., min_length=8, max_length=18)
    destination_account: str = Field(..., min_length=8, max_length=18)
    amount: float = Field(..., gt=0, le=10000)
    memo: str = Field(default="", max_length=120)

class ToolDefinition(BaseModel):
    name: str
    description: str
    risk: ToolRisk
    required_scope: str
    schema_model: type[BaseModel]
    estimated_cost_units: int
    handler: Callable[[BaseModel, OperationalContext], ToolResponse]

    model_config = ConfigDict(arbitrary_types_allowed=True)

def lookup_balance(payload: BaseModel, context: OperationalContext) -> ToolResponse:
    request = BalanceLookupRequest.model_validate(payload)
    if request.account_id not in context.allowed_accounts:
        return ToolResponse(is_error=True, content="SECURITY_VIOLATION: account outside session scope")

    # Real implementation calls read-only core ledger adapter over mTLS.
    return ToolResponse(
        is_error=False,
        content=f"Balance lookup completed for account {request.account_id}.",
        evidence_uri=f"evidence://ledger/balance/{request.account_id}",
        cost_units_used=1,
    )

def transfer_payment(payload: BaseModel, context: OperationalContext) -> ToolResponse:
    request = PaymentTransferRequest.model_validate(payload)
    if "money_movement:create" not in context.allowed_scopes:
        return ToolResponse(is_error=True, content="SECURITY_VIOLATION: missing money movement scope")
    if request.source_account not in context.allowed_accounts:
        return ToolResponse(is_error=True, content="SECURITY_VIOLATION: source account outside session scope")

    # Real implementation calls deterministic payment service adapter over mTLS.
    return ToolResponse(
        is_error=False,
        content="Payment transfer accepted for downstream deterministic processing.",
        evidence_uri="evidence://payments/transfer/request-123",
        cost_units_used=5,
    )

TOOL_REGISTRY: Dict[str, ToolDefinition] = {
    "lookup_balance": ToolDefinition(
        name="lookup_balance",
        description="Read a current account balance for an in-scope customer account.",
        risk=ToolRisk.READ_ONLY,
        required_scope="account:read",
        schema_model=BalanceLookupRequest,
        estimated_cost_units=1,
        handler=lookup_balance,
    ),
    "transfer_payment": ToolDefinition(
        name="transfer_payment",
        description="Submit a bounded payment transfer request for deterministic backend processing.",
        risk=ToolRisk.MONEY_MOVEMENT,
        required_scope="money_movement:create",
        schema_model=PaymentTransferRequest,
        estimated_cost_units=5,
        handler=transfer_payment,
    ),
}

def process_tool_request(tool_name: str, raw_payload: dict[str, Any], context: OperationalContext) -> ToolResponse:
    # 1. Reject hallucinated tool names.
    tool = TOOL_REGISTRY.get(tool_name)
    if tool is None:
        return ToolResponse(
            is_error=True,
            content=f"INVALID_TOOL_REQUEST: tool '{tool_name}' is not registered or approved."
        )

    # 2. Enforce per-session tool-call and cost budgets.
    if context.tool_calls_remaining <= 0:
        return ToolResponse(is_error=True, content="RATE_LIMIT_EXCEEDED: tool call budget exhausted")
    if context.token_budget_remaining < tool.estimated_cost_units:
        return ToolResponse(is_error=True, content="COST_LIMIT_EXCEEDED: insufficient session budget")

    # 3. Enforce scope before validating/executing.
    if tool.required_scope not in context.allowed_scopes:
        return ToolResponse(
            is_error=True,
            content=f"SCOPE_VIOLATION: required scope '{tool.required_scope}' is not present"
        )

    # 4. Reject hallucinated or malformed parameters.
    try:
        validated_payload = tool.schema_model.model_validate(raw_payload)
    except ValidationError as exc:
        return ToolResponse(
            is_error=True,
            content=f"SCHEMA_VALIDATION_FAILURE: rejected malformed tool payload: {exc}"
        )

    # 5. Execute only after registry, scope, budget, and schema gates pass.
    return tool.handler(validated_payload, context)

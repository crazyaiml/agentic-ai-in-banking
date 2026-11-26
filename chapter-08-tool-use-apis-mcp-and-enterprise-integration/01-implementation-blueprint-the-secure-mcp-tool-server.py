# Agentic AI in Banking, Chapter 8: Tool Use, APIs, MCP, and Enterprise Integration
# Section: Implementation Blueprint: The Secure MCP Tool Server
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

from pydantic import BaseModel, Field, field_validator
from typing import Dict, Any
import re

class SecurePaymentTransferSchema(BaseModel):
    """
    Strict structural verification schema for an enterprise payment transfer tool.
    Abstracts direct database access and enforces transaction boundaries.
    """
    source_account: str = Field(..., description="The alphanumeric identifier of the sender's DDA account.")
    destination_account: str = Field(..., description="The alphanumeric identifier of the recipient's account.")
    transfer_amount: float = Field(..., description="The total transaction amount in USD.")
    routing_transit_number: str = Field(..., description="The standard 9-digit ABA routing transit number.")

    @field_validator("source_account", "destination_account")
    @classmethod
    def validate_account_format(cls, value: str) -> str:
        # Enforce strict string sanitization to prevent injection vectors
        if not re.match(r"^[A-Z0-9]{8,18}$", value):
            raise ValueError("Account identifier format is invalid. Must be 8-18 alphanumeric characters.")
        return value

    @field_validator("transfer_amount")
    @classmethod
    def enforce_transaction_ceiling(cls, value: float) -> float:
        # Straight-through execution ceiling for autonomous workflows
        MAX_AUTONOMOUS_LIMIT = 10000.00
        if value <= 0:
            raise ValueError("Transfer amount must be greater than zero.")
        if value > MAX_AUTONOMOUS_LIMIT:
            raise ValueError(f"Transaction amount exceeds autonomous execution limit of ${MAX_AUTONOMOUS_LIMIT}.")
        return value

def process_mcp_tool_invocation(raw_agent_input: Dict[str, Any], operational_context: Dict[str, Any]) -> Dict[str, Any]:
    try:
        # Step 1: Force structural and boundary validation
        validated_payload = SecurePaymentTransferSchema(**raw_agent_input)
        
        # Step 2: Enforce session scoping: the source must be an account this customer may debit
        allowed_accounts = operational_context.get("authorized_account_ids", set())
        if validated_payload.source_account not in allowed_accounts:
            return {
                "is_error": True,
                "content": "SECURITY_VIOLATION: Agent attempted to move funds from an unassigned account context."
            }
            
        # Step 3: Call the secure backend system of record via microservice API
        # In a real system, this invokes an isolated gRPC client stub over mTLS
        return {
            "is_error": False,
            "content": f"TRANSACTION_SUCCESS: Securely transferred ${validated_payload.transfer_amount} from {validated_payload.source_account} to {validated_payload.destination_account}."
        }
        
    except Exception as e:
        return {
            "is_error": True,
            "content": f"VALIDATION_FAILURE: The requested tool invocation was blocked by enterprise guardrails: {str(e)}"
        }

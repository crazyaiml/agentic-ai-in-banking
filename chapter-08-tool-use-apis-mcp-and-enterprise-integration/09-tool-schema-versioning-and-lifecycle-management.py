# Agentic AI in Banking, Chapter 8: Tool Use, APIs, MCP, and Enterprise Integration
# Section: Tool Schema Versioning and Lifecycle Management
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

class TransferPaymentV2Request(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_account: str = Field(..., min_length=8, max_length=18)
    destination_account: str = Field(..., min_length=8, max_length=18)
    amount: float = Field(..., gt=0, le=10000)
    purpose_code: str = Field(..., description="ISO 20022 purpose code for cross-border reporting.")
    memo: str = Field(default="", max_length=120)
    tool_version: Literal["v2"] = "v2"

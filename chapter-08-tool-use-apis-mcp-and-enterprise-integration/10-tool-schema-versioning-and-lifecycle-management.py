# Agentic AI in Banking, Chapter 8: Tool Use, APIs, MCP, and Enterprise Integration
# Section: Tool Schema Versioning and Lifecycle Management
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Versions each tool still accepts; a retired version is removed here, not in the agent.
TOOL_REGISTRY_VERSIONS: dict[str, list[str]] = {"transfer_payment": ["v1", "v2"], "lookup_balance": ["v1"]}

def check_tool_version_compatibility(
    agent_declared_version: str,
    registered_tool_name: str,
) -> bool:
    supported_versions = TOOL_REGISTRY_VERSIONS.get(registered_tool_name, [])
    return agent_declared_version in supported_versions

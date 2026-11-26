# Agentic AI in Banking, Chapter 8: Tool Use, APIs, MCP, and Enterprise Integration
# Section: Abstracting Legacy SOAP, XML, and Mainframe Services
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

from minimal_enterprise_mcp_server_scaffold import *  # noqa: F403 (listing 02, copied as minimal_enterprise_mcp_server_scaffold.py)

# Builds on the MCP tool server scaffold above (BalanceLookupRequest, OperationalContext, ToolResponse).

def legacy_wire_status_adapter(validated_request: BalanceLookupRequest, context: OperationalContext) -> ToolResponse:
    # Agent sees only a typed tool. The adapter handles legacy XML/SOAP details.
    soap_body = f"""
    <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/">
      <soapenv:Body>
        <LookupWireStatus>
          <AccountId>{validated_request.account_id}</AccountId>
          <RequestingUser>{context.authenticated_user_id}</RequestingUser>
        </LookupWireStatus>
      </soapenv:Body>
    </soapenv:Envelope>
    """.strip()

    # Real implementation sends soap_body over an approved internal endpoint with mTLS.
    return ToolResponse(
        is_error=False,
        content="Legacy SOAP wire-status lookup completed through controlled adapter.",
        evidence_uri="evidence://legacy/wire/status/request-456",
        cost_units_used=2,
    )

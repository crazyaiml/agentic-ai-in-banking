# Agentic AI in Banking, Chapter 8: Tool Use, APIs, MCP, and Enterprise Integration
# Section: Streaming Tool Responses
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

from minimal_enterprise_mcp_server_scaffold import *  # noqa: F403 (listing 02, copied as minimal_enterprise_mcp_server_scaffold.py)

# Builds on the MCP tool server scaffold above (OperationalContext).
# initiate_graph_job() and poll_graph_job() stand for the graph service's asynchronous job API.
from typing import Generator, Any
import time

def streaming_entity_graph_query(
    query_params: dict[str, Any],
    context: OperationalContext,
) -> Generator[dict[str, Any], None, None]:
    """
    Yields partial results from a long-running entity graph traversal.
    Emits a completion sentinel as the final item.
    """
    # Validate and initiate the job against the graph backend.
    job_id = initiate_graph_job(query_params, context.session_id)

    for chunk in poll_graph_job(job_id):
        yield {
            "type": "partial_result",
            "job_id": job_id,
            "chunk_index": chunk.index,
            "data": chunk.payload,
            "checkpoint_uri": f"evidence://graph/{job_id}/chunk/{chunk.index}",
        }

    yield {
        "type": "completion",
        "job_id": job_id,
        "final_result_uri": f"evidence://graph/{job_id}/final",
        "status": "SUCCESS",
    }

-- Agentic AI in Banking, Chapter 12: Observability, Auditability, and Incident Response
-- Section: APM and Infrastructure Telemetry Correlation
-- Illustrative code: simplified to show a pattern, not production-ready.
-- https://github.com/crazyaiml/agentic-ai-in-banking

-- Identify agent sessions with tool timeout clusters
WITH timeout_sessions AS (
  SELECT session_id, infra_correlation_id,
         COUNT(*) AS timeout_count,
         MIN(event_timestamp_utc) AS window_start,
         MAX(event_timestamp_utc) AS window_end
  FROM agent_audit_traces
  WHERE tool_execution.tool_status = 'TIMEOUT'
    AND event_timestamp_utc BETWEEN :incident_start AND :incident_end
  GROUP BY session_id, infra_correlation_id
  HAVING COUNT(*) >= 3
),
-- Join against pod memory pressure events from infrastructure telemetry
pod_pressure AS (
  SELECT trace_id, MAX(memory_usage_percent) AS peak_memory_pct
  FROM pod_metrics
  WHERE metric_timestamp BETWEEN :incident_start AND :incident_end
    AND memory_usage_percent > 85
  GROUP BY trace_id
)
SELECT t.session_id, t.timeout_count, p.peak_memory_pct,
       CASE WHEN p.trace_id IS NOT NULL
            THEN 'MEMORY_PRESSURE_CORRELATED'
            ELSE 'INVESTIGATE_API_OR_NETWORK'
       END AS diagnosis_hint
FROM timeout_sessions t
LEFT JOIN pod_pressure p ON t.infra_correlation_id = p.trace_id;

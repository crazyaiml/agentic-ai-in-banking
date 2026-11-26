# Agentic AI in Banking, Chapter 15: Case Study: Fraud Investigation Copilot
# Section: Shared State Graph Schema
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from enum import Enum
from threading import RLock
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class InvestigationStatus(str, Enum):
    INITIALIZED = "INITIALIZED"
    INGESTING_EVIDENCE = "INGESTING_EVIDENCE"
    MAPPING_ENTITIES = "MAPPING_ENTITIES"
    ANALYZING_BEHAVIOR = "ANALYZING_BEHAVIOR"
    READY_FOR_REVIEW = "READY_FOR_REVIEW"
    ABANDONED = "ABANDONED"
    ROLLED_BACK = "ROLLED_BACK"


class StateVersion(BaseModel):
    version_id: int
    timestamp_utc: str
    actor: str
    reason: str
    snapshot: Dict[str, Any]


class FraudCaseSnapshot(BaseModel):
    case_id: str
    target_customer_id: str
    initial_alert_reason: str
    raw_transaction_logs: List[Dict[str, Any]] = Field(default_factory=list)
    entity_connections: Dict[str, Any] = Field(default_factory=dict)
    anomaly_explanations: List[str] = Field(default_factory=list)
    sar_narrative_draft: str = ""
    investigation_status: InvestigationStatus = InvestigationStatus.INITIALIZED
    abandoned_reason: Optional[str] = None


class ThreadSafeFraudCaseState:
    """
    Thread-safe shared state graph for a multi-agent fraud investigation.

    Design goals:
    - all mutations are locked;
    - every mutation creates a version snapshot;
    - rollback can restore a prior safe version;
    - abandoned investigations preserve evidence but block further mutation.
    """

    def __init__(self, case_id: str, target_customer_id: str, initial_alert_reason: str):
        self._lock = RLock()
        self._state = FraudCaseSnapshot(
            case_id=case_id,
            target_customer_id=target_customer_id,
            initial_alert_reason=initial_alert_reason,
        )
        self._history: List[StateVersion] = []
        self._record_version(actor="SYSTEM", reason="Case initialized")

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _record_version(self, actor: str, reason: str) -> None:
        self._history.append(
            StateVersion(
                version_id=len(self._history),
                timestamp_utc=self._now(),
                actor=actor,
                reason=reason,
                snapshot=deepcopy(self._state.model_dump()),
            )
        )

    def _ensure_mutable(self) -> None:
        if self._state.investigation_status in {
            InvestigationStatus.ABANDONED,
            InvestigationStatus.ROLLED_BACK,
        }:
            raise RuntimeError(f"Case is not mutable in status {self._state.investigation_status}")

    def read_snapshot(self) -> FraudCaseSnapshot:
        with self._lock:
            return deepcopy(self._state)

    def read_history(self) -> List[StateVersion]:
        with self._lock:
            return deepcopy(self._history)

    def update_status(self, status: InvestigationStatus, actor: str, reason: str) -> None:
        with self._lock:
            self._ensure_mutable()
            self._state.investigation_status = status
            self._record_version(actor=actor, reason=reason)

    def add_transaction_logs(self, logs: List[Dict[str, Any]], actor: str) -> None:
        with self._lock:
            self._ensure_mutable()
            self._state.investigation_status = InvestigationStatus.INGESTING_EVIDENCE
            self._state.raw_transaction_logs.extend(deepcopy(logs))
            self._record_version(actor=actor, reason=f"Added {len(logs)} transaction log records")

    def merge_entity_connections(self, connections: Dict[str, Any], actor: str) -> None:
        with self._lock:
            self._ensure_mutable()
            self._state.investigation_status = InvestigationStatus.MAPPING_ENTITIES
            for key, value in connections.items():
                self._state.entity_connections[key] = deepcopy(value)
            self._record_version(actor=actor, reason=f"Merged {len(connections)} entity connection groups")

    def add_anomaly_explanation(self, explanation: str, actor: str) -> None:
        with self._lock:
            self._ensure_mutable()
            self._state.investigation_status = InvestigationStatus.ANALYZING_BEHAVIOR
            self._state.anomaly_explanations.append(explanation)
            self._record_version(actor=actor, reason="Added anomaly explanation")

    def set_sar_narrative_draft(self, narrative: str, actor: str) -> None:
        with self._lock:
            self._ensure_mutable()
            self._state.sar_narrative_draft = narrative
            self._state.investigation_status = InvestigationStatus.READY_FOR_REVIEW
            self._record_version(actor=actor, reason="Generated SAR narrative draft for human review")

    def rollback_to_version(self, version_id: int, actor: str, reason: str) -> None:
        with self._lock:
            self._ensure_mutable()      # an abandoned case stays frozen; rollback must not reopen it
            matching = [version for version in self._history if version.version_id == version_id]
            if not matching:
                raise ValueError(f"Unknown state version: {version_id}")

            self._state = FraudCaseSnapshot(**deepcopy(matching[0].snapshot))
            self._record_version(actor=actor, reason=f"Rollback to version {version_id}: {reason}")

    def abandon_investigation(self, actor: str, reason: str) -> str:
        """
        Abandonment freezes the case, preserves evidence, and returns an abandonment token.
        It does not delete the record because fraud investigations require audit retention.
        """
        with self._lock:
            self._state.investigation_status = InvestigationStatus.ABANDONED
            self._state.abandoned_reason = reason
            token = f"ABANDONED::{self._state.case_id}::{uuid4()}"
            self._record_version(actor=actor, reason=f"Investigation abandoned: {reason}; token={token}")
            return token

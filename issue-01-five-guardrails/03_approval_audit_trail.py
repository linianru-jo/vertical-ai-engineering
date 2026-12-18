"""
Guardrail #3: Approvals & Audit Trail (State Management)
Vertical AI Engineering - Issue #1: Why Vertical AI Fails in Production
https://verticalaieng.substack.com/p/why-vertical-ai-fails-in-production

Key guarantees:
1. A re-run can NEVER silently overwrite a human-approved record.
2. Every approval, dismissal, override, and blocked overwrite is permanently logged.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List


class RecordState(str, Enum):
    DRAFT = "DRAFT"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    DISMISSED = "DISMISSED"


class ApprovalLockError(RuntimeError):
    """Raised when an automated pipeline tries to overwrite a human-approved record."""


@dataclass(frozen=True)
class AuditEntry:
    timestamp_utc: str
    record_id: str
    actor: str
    action: str
    reason: str
    payload_snapshot: Dict[str, object]


@dataclass
class WorkflowRecord:
    record_id: str
    data: Dict[str, object]
    state: RecordState = RecordState.DRAFT
    approved_by: str | None = None
    version: int = 1


class AuditedWorkflowStore:
    """In-memory state machine demonstrating approval locking and append-only audit trails."""

    def __init__(self) -> None:
        self._records: Dict[str, WorkflowRecord] = {}
        self._audit_log: List[AuditEntry] = []

    def _log(self, record_id: str, actor: str, action: str, reason: str, data: Dict[str, object]) -> None:
        self._audit_log.append(
            AuditEntry(
                timestamp_utc=datetime.now(timezone.utc).isoformat(),
                record_id=record_id,
                actor=actor,
                action=action,
                reason=reason,
                payload_snapshot=dict(data),
            )
        )

    def upsert_ai_extraction(self, record_id: str, extracted: Dict[str, object], actor: str = "ai-pipeline") -> WorkflowRecord:
        existing = self._records.get(record_id)
        if existing and existing.state == RecordState.APPROVED:
            self._log(
                record_id=record_id,
                actor=actor,
                action="BLOCKED_OVERWRITE",
                reason=f"Record locked by human approval ({existing.approved_by})",
                data=extracted,
            )
            raise ApprovalLockError(
                f"Cannot overwrite APPROVED record '{record_id}' (approved by {existing.approved_by})."
            )

        if existing:
            existing.data = dict(extracted)
            existing.state = RecordState.PENDING_REVIEW
            existing.version += 1
            record = existing
        else:
            record = WorkflowRecord(record_id=record_id, data=dict(extracted), state=RecordState.PENDING_REVIEW)
            self._records[record_id] = record

        self._log(record_id, actor, "AI_UPSERT", "Automated extraction submitted for review", record.data)
        return record

    def approve(self, record_id: str, reviewer: str, reason: str) -> WorkflowRecord:
        record = self._records[record_id]
        record.state = RecordState.APPROVED
        record.approved_by = reviewer
        record.version += 1
        self._log(record_id, reviewer, "HUMAN_APPROVE", reason, record.data)
        return record

    def dismiss(self, record_id: str, reviewer: str, reason: str) -> WorkflowRecord:
        record = self._records[record_id]
        record.state = RecordState.DISMISSED
        record.version += 1
        self._log(record_id, reviewer, "HUMAN_DISMISS", reason, record.data)
        return record

    def get_record(self, record_id: str) -> WorkflowRecord:
        return self._records[record_id]

    def audit_trail(self, record_id: str) -> List[AuditEntry]:
        return [e for e in self._audit_log if e.record_id == record_id]


if __name__ == "__main__":
    store = AuditedWorkflowStore()
    store.upsert_ai_extraction("FINDING-42", {"risk": "high", "clause": "Section 4.2"})
    store.approve("FINDING-42", reviewer="lead-auditor@company.com", reason="Verified against signed contract")

    try:
        store.upsert_ai_extraction("FINDING-42", {"risk": "low", "clause": "Section 4.2"})
        raise AssertionError("Expected ApprovalLockError")
    except ApprovalLockError:
        pass

    actions = [e.action for e in store.audit_trail("FINDING-42")]
    assert actions == ["AI_UPSERT", "HUMAN_APPROVE", "BLOCKED_OVERWRITE"]
    assert store.get_record("FINDING-42").data["risk"] == "high"
    print("Guardrail #3 (Approvals & Audit Trail) passed:", actions)

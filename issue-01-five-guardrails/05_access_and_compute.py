"""
Guardrail #5: Privacy, Access & Compute
Vertical AI Engineering - Issue #1: Why Vertical AI Fails in Production
https://verticalaieng.substack.com/p/why-vertical-ai-fails-in-production

Key guarantees:
1. Enforce server-side tenant/owner isolation on every file, job, and prompt lookup.
2. Restrict expensive GPU/batch controls strictly to admins.
3. Route interactive daytime traffic vs. overnight local GPU batch queues and check 10x cost math.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Literal


@dataclass(frozen=True)
class UserContext:
    user_id: str
    role: Literal["member", "admin"] = "member"


@dataclass(frozen=True)
class JobRecord:
    job_id: str
    owner_id: str
    contains_sensitive_data: bool
    summary: str


class IsolatedWorkbench:
    """Server-side authorization boundary preventing ID-guessing across users."""

    def __init__(self) -> None:
        self._jobs: Dict[str, JobRecord] = {}

    def register_job(self, job: JobRecord) -> None:
        self._jobs[job.job_id] = job

    def get_job(self, requester: UserContext, job_id: str) -> JobRecord:
        job = self._jobs.get(job_id)
        if job is None:
            raise KeyError(f"Job '{job_id}' not found.")
        if requester.role != "admin" and job.owner_id != requester.user_id:
            raise PermissionError(
                f"Access denied: user '{requester.user_id}' cannot read job '{job_id}' owned by another user."
            )
        return job

    def set_gpu_schedule(self, requester: UserContext, window: str) -> str:
        if requester.role != "admin":
            raise PermissionError("Access denied: GPU schedule controls require admin role.")
        return f"GPU batch window updated to {window} by {requester.user_id}"


def route_compute_target(
    contains_sensitive_data: bool,
    workload: Literal["interactive", "batch"],
    local_hour: int,
    overnight_start: int = 1,
    overnight_end: int = 8,
) -> str:
    """Choose execution target based on data sensitivity and time-sliced GPU schedule."""
    if contains_sensitive_data:
        if workload == "batch" and not (overnight_start <= local_hour < overnight_end):
            return "LOCAL_GPU_OVERNIGHT_QUEUE"
        return "LOCAL_GPU_IMMEDIATE"

    if workload == "batch" and (overnight_start <= local_hour < overnight_end):
        return "LOCAL_GPU_IMMEDIATE"
    return "CLOUD_API_SANITIZED"


def estimate_scale_cost(docs_per_month: int, cost_per_doc_usd: float, scale_factor: int = 10) -> Dict[str, float]:
    """Quick 10x volume sanity check before moving a workflow out of pilot."""
    current = round(docs_per_month * cost_per_doc_usd, 2)
    scaled = round(docs_per_month * scale_factor * cost_per_doc_usd, 2)
    return {
        "current_monthly_usd": current,
        "scaled_monthly_usd": scaled,
        "scale_factor": float(scale_factor),
    }


if __name__ == "__main__":
    wb = IsolatedWorkbench()
    alice = UserContext("user-alice", role="member")
    bob = UserContext("user-bob", role="member")
    admin = UserContext("ops-admin", role="admin")

    wb.register_job(JobRecord("job-001", owner_id="user-alice", contains_sensitive_data=True, summary="Audit Q4"))
    assert wb.get_job(alice, "job-001").summary == "Audit Q4"

    try:
        wb.get_job(bob, "job-001")
        raise AssertionError("Expected PermissionError for cross-user access")
    except PermissionError:
        pass

    assert route_compute_target(True, "batch", local_hour=14) == "LOCAL_GPU_OVERNIGHT_QUEUE"
    assert route_compute_target(True, "batch", local_hour=3) == "LOCAL_GPU_IMMEDIATE"
    assert route_compute_target(False, "interactive", local_hour=14) == "CLOUD_API_SANITIZED"
    assert wb.set_gpu_schedule(admin, "01:00-08:00").startswith("GPU batch window updated")
    cost = estimate_scale_cost(docs_per_month=5000, cost_per_doc_usd=0.04, scale_factor=10)
    assert cost["scaled_monthly_usd"] == 2000.0
    print("Guardrail #5 (Privacy, Access & Compute) passed:", cost)

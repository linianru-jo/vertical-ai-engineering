"""Unit tests covering Guardrails #2-#5 (standard library only)."""

from __future__ import annotations

import importlib.util
import pathlib
import sys
import unittest
from datetime import date
from decimal import Decimal

_BASE = pathlib.Path(__file__).resolve().parent.parent / "issue-01-five-guardrails"


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, _BASE / filename)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


g2 = _load("rules_vs_judgment", "02_rules_vs_judgment.py")
g3 = _load("approval_audit_trail", "03_approval_audit_trail.py")
g4 = _load("regression_and_review", "04_regression_and_review.py")
g5 = _load("access_and_compute", "05_access_and_compute.py")


class TestGuardrail2RulesVsJudgment(unittest.TestCase):
    def test_hard_rule_failure_blocks_llm_call(self) -> None:
        called = {"count": 0}

        def fake_llm(facts, notes):
            called["count"] += 1
            return {"recommendation": "PROPOSE_APPROVAL", "rationale": "ok"}

        claim = g2.ExpenseClaim(
            claim_id="EXP-1",
            claim_date=date(2025, 12, 31),
            policy_effective_from=date(2026, 1, 1),
            policy_effective_to=date(2026, 12, 31),
            declared_total=Decimal("100.00"),
            line_items=[g2.LineItem("Meals", Decimal("50.00"), "meals")],
            attachments=[],
        )
        res = g2.evaluate_claim(claim, fake_llm)
        self.assertEqual(res["decision"], "BLOCKED_BY_CODE")
        self.assertFalse(res["llm_called"])
        self.assertEqual(called["count"], 0)
        self.assertEqual(len(res["failures"]), 3)

    def test_valid_claim_passes_verified_facts_to_llm(self) -> None:
        claim = g2.ExpenseClaim(
            claim_id="EXP-2",
            claim_date=date(2026, 6, 1),
            policy_effective_from=date(2026, 1, 1),
            policy_effective_to=date(2026, 12, 31),
            declared_total=Decimal("60.00"),
            line_items=[g2.LineItem("Client lunch", Decimal("60.00"), "meals")],
            attachments=["r1.pdf"],
            notes="Client dinner follow-up",
        )
        res = g2.evaluate_claim(claim, g2._demo_llm)
        self.assertTrue(res["llm_called"])
        self.assertEqual(res["verified_facts"]["computed_total"], "60.00")


class TestGuardrail3ApprovalAuditTrail(unittest.TestCase):
    def test_approved_record_cannot_be_overwritten_and_logs_block(self) -> None:
        store = g3.AuditedWorkflowStore()
        store.upsert_ai_extraction("REC-1", {"status": "flagged"})
        store.approve("REC-1", reviewer="alice@corp.com", reason="Verified")

        with self.assertRaises(g3.ApprovalLockError):
            store.upsert_ai_extraction("REC-1", {"status": "clear"})

        self.assertEqual(store.get_record("REC-1").data["status"], "flagged")
        actions = [e.action for e in store.audit_trail("REC-1")]
        self.assertEqual(actions, ["AI_UPSERT", "HUMAN_APPROVE", "BLOCKED_OVERWRITE"])


class TestGuardrail4RegressionAndReview(unittest.TestCase):
    def test_regression_suite_catches_broken_edit(self) -> None:
        cases = [g4.RegressionCase("BUG-1", "Strip zero-width", "A\u200bB", "AB")]
        bad = g4.run_regression_suite(cases, lambda s: s)
        good = g4.run_regression_suite(cases, lambda s: s.replace("\u200b", ""))
        self.assertFalse(bad.ok)
        self.assertTrue(good.ok)

    def test_review_validator_rejects_looks_good(self) -> None:
        self.assertFalse(g4.validate_review_output("Looks good!")["accepted"])
        self.assertFalse(g4.validate_review_output("LGTM")["accepted"])
        self.assertTrue(g4.validate_review_output("No defects found.")["accepted"])
        self.assertTrue(
            g4.validate_review_output("[R1] FAIL - Severity: Major - Missing guard")["accepted"]
        )


class TestGuardrail5AccessAndCompute(unittest.TestCase):
    def test_tenant_isolation_and_admin_only_gpu_controls(self) -> None:
        wb = g5.IsolatedWorkbench()
        alice = g5.UserContext("alice", role="member")
        bob = g5.UserContext("bob", role="member")
        admin = g5.UserContext("admin", role="admin")
        wb.register_job(g5.JobRecord("J-9", "alice", True, "Confidential"))

        self.assertEqual(wb.get_job(alice, "J-9").job_id, "J-9")
        with self.assertRaises(PermissionError):
            wb.get_job(bob, "J-9")
        with self.assertRaises(PermissionError):
            wb.set_gpu_schedule(alice, "01:00-08:00")
        self.assertIn("01:00-08:00", wb.set_gpu_schedule(admin, "01:00-08:00"))

    def test_compute_routing_and_scale_math(self) -> None:
        self.assertEqual(g5.route_compute_target(True, "batch", 15), "LOCAL_GPU_OVERNIGHT_QUEUE")
        self.assertEqual(g5.route_compute_target(True, "batch", 3), "LOCAL_GPU_IMMEDIATE")
        self.assertEqual(g5.route_compute_target(False, "interactive", 15), "CLOUD_API_SANITIZED")
        self.assertEqual(g5.estimate_scale_cost(1000, 0.05, 10)["scaled_monthly_usd"], 500.0)


if __name__ == "__main__":
    unittest.main()

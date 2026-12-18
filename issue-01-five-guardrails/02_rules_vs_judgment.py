"""
Guardrail #2: Code for Rules, AI for Judgment
Vertical AI Engineering - Issue #1: Why Vertical AI Fails in Production
https://verticalaieng.substack.com/p/why-vertical-ai-fails-in-production

Put hard, deterministic checks (math, dates, required files, schema) in plain testable code.
Pass only verified facts and genuine gray areas to the LLM.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Callable, Dict, List


@dataclass
class LineItem:
    description: str
    amount: Decimal
    category: str


@dataclass
class ExpenseClaim:
    claim_id: str
    claim_date: date
    policy_effective_from: date
    policy_effective_to: date
    declared_total: Decimal
    line_items: List[LineItem]
    attachments: List[str]
    notes: str = ""


@dataclass
class RuleCheckResult:
    passed: bool
    hard_failures: List[str] = field(default_factory=list)
    verified_facts: Dict[str, object] = field(default_factory=dict)


def run_hard_rules(claim: ExpenseClaim) -> RuleCheckResult:
    """Deterministic business checks that must never be guessed by a probabilistic model."""
    failures: List[str] = []

    if not claim.attachments:
        failures.append("MISSING_RECEIPT: At least one itemized receipt attachment is required.")

    if not (claim.policy_effective_from <= claim.claim_date <= claim.policy_effective_to):
        failures.append(
            f"OUT_OF_POLICY_WINDOW: Claim date {claim.claim_date} is outside "
            f"{claim.policy_effective_from}..{claim.policy_effective_to}."
        )

    if any(item.amount <= Decimal("0") for item in claim.line_items):
        failures.append("INVALID_LINE_AMOUNT: Every line item must have a positive amount.")

    computed_total = sum((item.amount for item in claim.line_items), Decimal("0"))
    if computed_total != claim.declared_total:
        failures.append(
            f"ARITHMETIC_MISMATCH: Declared total {claim.declared_total} != "
            f"computed sum {computed_total}."
        )

    facts = {
        "claim_id": claim.claim_id,
        "computed_total": str(computed_total),
        "line_count": len(claim.line_items),
        "attachment_count": len(claim.attachments),
    }
    return RuleCheckResult(passed=len(failures) == 0, hard_failures=failures, verified_facts=facts)


def evaluate_claim(
    claim: ExpenseClaim,
    llm_judgment_fn: Callable[[Dict[str, object], str], Dict[str, str]],
) -> Dict[str, object]:
    """Run deterministic code first; call the LLM ONLY if hard rules pass."""
    rule_result = run_hard_rules(claim)
    if not rule_result.passed:
        return {
            "decision": "BLOCKED_BY_CODE",
            "llm_called": False,
            "failures": rule_result.hard_failures,
            "verified_facts": rule_result.verified_facts,
        }

    # The LLM sees verified facts + gray-area notes, never raw unvalidated arithmetic
    judgment = llm_judgment_fn(rule_result.verified_facts, claim.notes)
    return {
        "decision": judgment.get("recommendation", "NEEDS_HUMAN_REVIEW"),
        "llm_called": True,
        "verified_facts": rule_result.verified_facts,
        "llm_rationale": judgment.get("rationale", ""),
    }


def _demo_llm(verified_facts: Dict[str, object], notes: str) -> Dict[str, str]:
    if "client dinner" in notes.lower():
        return {
            "recommendation": "PROPOSE_APPROVAL",
            "rationale": f"Verified total ${verified_facts['computed_total']} matches standard client hospitality.",
        }
    return {
        "recommendation": "NEEDS_HUMAN_REVIEW",
        "rationale": "Business purpose in notes is ambiguous; route to reviewer.",
    }


if __name__ == "__main__":
    bad_claim = ExpenseClaim(
        claim_id="EXP-101",
        claim_date=date(2026, 3, 15),
        policy_effective_from=date(2026, 1, 1),
        policy_effective_to=date(2026, 12, 31),
        declared_total=Decimal("90.00"),
        line_items=[LineItem("Lunch", Decimal("45.00"), "meals"), LineItem("Taxi", Decimal("30.00"), "transport")],
        attachments=[],
        notes="Client dinner",
    )
    r_bad = evaluate_claim(bad_claim, _demo_llm)
    assert r_bad["decision"] == "BLOCKED_BY_CODE" and r_bad["llm_called"] is False

    good_claim = ExpenseClaim(
        claim_id="EXP-102",
        claim_date=date(2026, 3, 15),
        policy_effective_from=date(2026, 1, 1),
        policy_effective_to=date(2026, 12, 31),
        declared_total=Decimal("75.00"),
        line_items=[LineItem("Client dinner", Decimal("75.00"), "meals")],
        attachments=["receipt_102.pdf"],
        notes="Client dinner with audit team",
    )
    r_good = evaluate_claim(good_claim, _demo_llm)
    assert r_good["decision"] == "PROPOSE_APPROVAL" and r_good["llm_called"] is True
    print("Guardrail #2 (Code for Rules, AI for Judgment) passed:", r_good)

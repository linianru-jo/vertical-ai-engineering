"""
Guardrail #4: Regression Tests & Second-Opinion Review
Vertical AI Engineering - Issue #1: Why Vertical AI Fails in Production
https://verticalaieng.substack.com/p/why-vertical-ai-fails-in-production

Key guarantees:
1. Freeze past production bugs as permanent regression fixtures before shipping prompt/parser edits.
2. Build a strict Cross-Family Adversarial Review prompt and reject vague "Looks good" rubber-stamps.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List


@dataclass(frozen=True)
class RegressionCase:
    case_id: str
    description: str
    raw_input: str
    expected_output: str


@dataclass(frozen=True)
class RegressionReport:
    total: int
    passed: int
    failed_cases: List[str]

    @property
    def ok(self) -> bool:
        return len(self.failed_cases) == 0


def run_regression_suite(
    cases: List[RegressionCase],
    extractor_fn: Callable[[str], str],
) -> RegressionReport:
    """Run frozen real-world edge cases before shipping any parser or prompt edit."""
    failed: List[str] = []
    for case in cases:
        actual = extractor_fn(case.raw_input)
        if actual != case.expected_output:
            failed.append(
                f"{case.case_id} ({case.description}): expected={case.expected_output!r}, actual={actual!r}"
            )
    return RegressionReport(total=len(cases), passed=len(cases) - len(failed), failed_cases=failed)


def build_adversarial_review_prompt(artifact: str, checklist: List[str]) -> str:
    """Build an author-blind prompt for an independent model family."""
    numbered = "\n".join(f"- [R{i}] {item}" for i, item in enumerate(checklist, start=1))
    return (
        "You are an independent reviewer. Your only job is to FIND DEFECTS, not confirm that the artifact works.\n"
        'Assume defects exist until proven otherwise. If none are found, explicitly write "No defects found" — '
        'never write "Looks good."\n\n'
        "Review rules:\n"
        "1. Judge strictly against the final artifact and contract checklist below. Do not guess the author's intent.\n"
        "2. Check every requirement one by one: PASS / FAIL / NEEDS CONTEXT.\n"
        "3. For each defect, report: Severity (Critical / Major / Minor / Suggestion), exact location, "
        "reproducible trigger, actual vs. expected behavior, and a concrete fix.\n"
        "4. Skip style nitpicks. Report only issues that cause real bugs, permission leaks, or data corruption.\n\n"
        f"Contract checklist:\n{numbered}\n\n"
        f"Final artifact:\n{artifact}"
    )


def validate_review_output(review_text: str) -> Dict[str, object]:
    """Reject low-signal rubber-stamps and verify structured defect reporting."""
    normalized = review_text.strip()
    lowered = normalized.lower()
    if "looks good" in lowered or "lgtm" in lowered:
        return {"accepted": False, "reason": "Rubber-stamp phrase detected ('Looks good' / 'LGTM')."}
    if "no defects found" in lowered:
        return {"accepted": True, "has_defects": False}
    has_verdict = any(tok in normalized for tok in ("PASS", "FAIL", "NEEDS CONTEXT"))
    has_severity = any(sev in normalized for sev in ("Critical", "Major", "Minor", "Suggestion"))
    if has_verdict and has_severity:
        return {"accepted": True, "has_defects": True}
    return {
        "accepted": False,
        "reason": "Review must explicitly say 'No defects found' or include PASS/FAIL/NEEDS CONTEXT + Severity.",
    }


if __name__ == "__main__":
    fixtures = [
        RegressionCase("BUG-001", "Strip trailing currency noise", "USD 1,250.00*", "1250.00"),
        RegressionCase("BUG-002", "Handle zero-width space in invoice ID", "INV\u200b-9001", "INV-9001"),
    ]
    clean_extractor = lambda s: s.replace("USD", "").replace(",", "").replace("*", "").replace("\u200b", "").strip()
    report = run_regression_suite(fixtures, clean_extractor)
    assert report.ok is True

    prompt = build_adversarial_review_prompt("def approve(): ...", ["Enforce server-side owner check"])
    assert "FIND DEFECTS" in prompt
    assert validate_review_output("Looks good to me!")["accepted"] is False
    assert validate_review_output("No defects found.")["accepted"] is True
    assert validate_review_output("[R1] FAIL - Severity: Critical - Missing owner check")["accepted"] is True
    print("Guardrail #4 (Regression & Second-Opinion Review) passed:", report)

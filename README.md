# Vertical AI Engineering

**Production guardrails, runnable code modules, unit tests, checklists, and review templates for regulated and vertical AI workflows.**

[![CI](https://github.com/linianru-jo/vertical-ai-engineering/actions/workflows/ci.yml/badge.svg)](https://github.com/linianru-jo/vertical-ai-engineering/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](issue-01-five-guardrails/safe_ingest.py)
[![Zero External Dependencies](https://img.shields.io/badge/Dependencies-Stdlib%20Only-brightgreen.svg)](tests/test_all_guardrails.py)

Real industries — audit, finance, legal, healthcare, compliance, and operations — don't judge an AI tool by its best 5% of outputs. They judge it by what happens on the **worst 5% of inputs**.

This repository contains minimal, zero-bloat engineering guardrails for all **5 production layers** — copy them into your own pipeline and run every test locally in under 1 second with **zero external packages and zero paid API keys**.

---

## Architecture: The 5-Layer Guardrail Stack

Most teams spend 80% of their effort tweaking prompts in Layer 2. In production, the other four layers are what break first.

```mermaid
flowchart TD
    L1["1. Clean Data & Sources<br/>Strip hidden HTML/Unicode · Atomic source replacement · Source links"]
    L2["2. Code for Rules, AI for Judgment<br/>Math, dates & schemas in code · Gray areas to the LLM"]
    L3["3. Approvals & Audit Trail<br/>Lock human-approved records · Log overrides & blocked actions"]
    L4["4. Regression Tests & Second-Opinion Review<br/>Freeze past bugs as tests · Cross-family adversarial review"]
    L5["5. Privacy, Access & Compute<br/>Local models for sensitive files · Server-side isolation · GPU scheduling"]

    L1 --> L2 --> L3 --> L4 --> L5
```

---

## Quick Start

Requires only Python 3.9+ (standard library only, no `pip install` needed):

```bash
# Run all 11 unit tests covering all 5 guardrails
python -m unittest discover -s tests -v

# Or run any individual guardrail demo directly
python issue-01-five-guardrails/safe_ingest.py
python issue-01-five-guardrails/02_rules_vs_judgment.py
python issue-01-five-guardrails/03_approval_audit_trail.py
python issue-01-five-guardrails/04_regression_and_review.py
python issue-01-five-guardrails/05_access_and_compute.py
```

---

## The 5 Production Guardrails (Issue #1 — All Runnable & Tested)

| Layer | Guardrail | Runnable Module | What It Proves in Tests |
| :--- | :--- | :--- | :--- |
| **1** | Clean Data & Sources | [`safe_ingest.py`](issue-01-five-guardrails/safe_ingest.py) | Strips `display:none` / `font-size:0` / `opacity:0` / zero-width prompt injections; aborts invisible-only uploads without wiping existing chunks; atomically swaps 2024 → 2026 chunks per `source_tag`. |
| **2** | Code for Rules, AI for Judgment | [`02_rules_vs_judgment.py`](issue-01-five-guardrails/02_rules_vs_judgment.py) | Runs deterministic checks (missing receipts, date windows, decimal sums) in plain code first; blocks bad claims with zero LLM calls and passes only verified facts to the model. |
| **3** | Approvals & Audit Trail | [`03_approval_audit_trail.py`](issue-01-five-guardrails/03_approval_audit_trail.py) | Enforces an immutable approval lock (`ApprovalLockError`) so automated re-runs can never overwrite human-approved records; permanently logs every action and blocked overwrite. |
| **4** | Regression Tests & Second-Opinion Review | [`04_regression_and_review.py`](issue-01-five-guardrails/04_regression_and_review.py) · [`adversarial-review-prompt.md`](issue-01-five-guardrails/adversarial-review-prompt.md) | Freezes past production bugs as permanent regression fixtures; builds author-blind cross-family review prompts and rejects rubber-stamp `"Looks good"` / `"LGTM"` responses. |
| **5** | Privacy, Access & Compute | [`05_access_and_compute.py`](issue-01-five-guardrails/05_access_and_compute.py) | Enforces server-side owner isolation (blocks cross-user ID guessing) and admin-only GPU controls; routes sensitive batch jobs to overnight local GPUs and checks 10× scale cost math. |

Plus: [`production-readiness-checklist.md`](issue-01-five-guardrails/production-readiness-checklist.md) — a copy-pasteable 10-point Markdown checklist before shipping any vertical AI workflow to production.

---

## Roadmap

| Release / Issue | Topic | Target | Status |
| :--- | :--- | :--- | :--- |
| **`v0.1.0` / Issue #1** | 5 Production Guardrails Toolkit (all 5 runnable Python modules + 11 unit tests + checklist) | Dec 18, 2026 | Live |
| **Issue #2** | Beyond Naive RAG: Dirty Input Sanitization, Prompt-Injection Defense & Safe Updates | Dec 31, 2026 | Planned |
| **Issue #3** | Code for Rules, AI for Judgment: Hybrid Pipelines (Python + TypeScript) | Jan 14, 2027 | Planned |
| **Issue #4** | Second-Opinion AI: Automated Cross-Family Review Harness | Jan 28, 2027 | Planned |
| **Issue #5** | Private AI on Consumer GPUs: Time-Sliced Scheduling & Cost Math | Feb 11, 2027 | Planned |

---

## Deep-Dive Essays

Each module accompanies an engineering write-up in the **[Vertical AI Engineering](https://verticalaieng.substack.com)** newsletter by `lizg`:

- Issue #1: [Why Vertical AI Fails in Production (and the 5 Guardrails That Fix It)](https://verticalaieng.substack.com/p/why-vertical-ai-fails-in-production)

---

## License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for details.

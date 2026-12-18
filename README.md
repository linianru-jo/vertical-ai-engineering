# Vertical AI Engineering

Runnable code skeletons, production checklists, and review templates from the **[Vertical AI Engineering](https://verticalaieng.substack.com)** newsletter by `lizg`.

Real industries — audit, finance, legal, healthcare, compliance, and operations — don't judge an AI tool by its best 5% of outputs. They judge it by what happens on the worst 5% of inputs. This repository holds the practical engineering guardrails wrapped around the model.

## Repository Contents

| Issue | Topic | Files | Status |
| :--- | :--- | :--- | :--- |
| **Issue #1** | [Why Vertical AI Fails in Production (and the 5 Guardrails That Fix It)](https://verticalaieng.substack.com/p/why-vertical-ai-fails-in-production) | [`safe_ingest.py`](issue-01-five-guardrails/safe_ingest.py) · [`adversarial-review-prompt.md`](issue-01-five-guardrails/adversarial-review-prompt.md) · [`production-readiness-checklist.md`](issue-01-five-guardrails/production-readiness-checklist.md) | Published |
| **Issue #2** | Beyond Naive RAG: Cleaning Dirty Inputs, Stopping Prompt Injection, and Safe Source Updates | Coming Dec 31, 2026 | Planned |
| **Issue #3** | Code for Rules, AI for Judgment: Designing Hybrid Pipelines for Regulated Work | Coming Jan 14, 2027 | Planned |
| **Issue #4** | Second-Opinion AI: Using Cross-Family Review to Catch Blind Spots | Coming Jan 28, 2027 | Planned |
| **Issue #5** | Private AI on Consumer GPUs: Time-Sliced Compute & Cost Math | Coming Feb 11, 2027 | Planned |

## Quick Start (Issue #1)

No third-party packages required (Python 3.9+ standard library only):

```bash
python issue-01-five-guardrails/safe_ingest.py
```

The self-test verifies three ingestion guardrails:
1. Strips visually hidden HTML (`display:none`, `font-size:0`, etc.) and zero-width Unicode characters before emptiness checks.
2. Aborts invisible-only uploads without wiping existing indexed chunks.
3. Atomically replaces old chunks for a single `source_tag` so updated policies never blend with outdated ones.

## License

MIT — adapt and reuse freely in your own workflows.

# The 10-Point Vertical AI Production Readiness Checklist

From **[Vertical AI Engineering — Issue #1](https://verticalaieng.substack.com/p/why-vertical-ai-fails-in-production)**.

Before moving any vertical AI workflow from pilot to production, check off these ten questions:

- [ ] **1. Clean inputs:** Are invisible characters, hidden HTML/CSS text, and broken encodings stripped before indexing or prompting?
- [ ] **2. Safe updates:** If a source document is edited and re-uploaded, are old chunks atomically replaced with zero stale duplicates?
- [ ] **3. Hard rules in code:** Have all math, date, format, and missing-item checks moved out of prompts into testable code?
- [ ] **4. Two-click verification:** Can a reviewer jump from any AI finding straight to the exact source file and version?
- [ ] **5. Approval lock:** Is it impossible for a re-run to overwrite a human-approved record?
- [ ] **6. Audit trail:** Are overrides, dismissals, and blocked actions permanently logged?
- [ ] **7. Regression tests:** Do you run an automated test suite built from past bugs before shipping prompt or parser changes?
- [ ] **8. Safe fallbacks:** If a model times out, returns broken JSON, or refuses, does the system degrade cleanly without corrupting state?
- [ ] **9. Access isolation:** Can User A guess an ID or URL to view User B's files, prompts, or outputs?
- [ ] **10. Scale math:** Do you know your per-document cost at 10x today's volume?

> If you answered "no" or "not sure" to more than three of these, stop tweaking your prompt — your biggest wins are in the five guardrails around the model.

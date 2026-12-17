# Trace Verification Implementation Plan

> **For agentic workers**  Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task by task. Track steps with checkboxes.

**Goal**  Verify the first phase of pytest-tlaplus against independent expectations and explain the result to open source developers.

**Architecture**  Use the existing Contract interface and a standalone delivery model. Keep the oracle in tests and the developer diagrams in the README. Preserve the seven-phase checklist as the project record.

**Tech Stack**  Python 3.11+, pytest 8+, TLC 1.7.4 distribution, Mermaid.

**Spec**  [Approved design](../specs/2026-12-14-trace-verification-design.md)

## Global Constraints

- Run from the project root with Java on PATH and an absolute TLA2TOOLS_JAR.
- Check the baseline and complete phase acceptance tests before production changes.
- One initial sample, one step per subsequent sample, scalar fields only.
- Keep framework packages optional. No additional runtime dependencies.

## Review Focus

- Reject an illegal initial sample at index 1 even if later samples are legal.
- Reject a dropped intermediate checkpoint as an illegal jump.
- Keep tool errors separate from negative fault evidence.
- Reject incomplete observations even when the last snapshot is legal.
- Explain why a healthy control and a detected fault both earn a pass.

---

### Task 1: Prove the bounded trace verdicts

**Files**  Create `examples/Delivery.tla`, `examples/Delivery.cfg` and `tests/test_delivery.py`.
Modify `tests/test_contract.py` and `src/pytest_tlaplus/contract.py` if checks expose a gap.

**Interfaces**  Consume `Contract.check(observations, *, scenario=None, fault=None)`.
Preserve `TraceMismatch.observation` as a one-based index. Produce the delivery model for Task 2.

- [x] Reproduce the 42-test baseline and standalone approval TLC check.
- [x] Write `test_delivery_history` using the four literal legal prefixes `SC`, `SR`, `SCB`, `SRB`. Generate all pairs and triples. For each rejected sequence assert `exc.value.observation == first_bad_prefix`.
- [x] Add tests for missing fields, skipped middle state, malformed modules, unbound constants, timeout and ambiguous TLC output. A bad field raises `ValueError`. Checker failures raise `ToolError`.
- [x] Run `.venv/bin/pytest -q tests/test_contract.py tests/test_delivery.py` before edits to the checker. Verify failures are classified correctly and challenge a passing oracle with a defective transition.
- [x] If needed, tighten `_run_tlc(module: Path, wrapper: str) -> None` to reject unfamiliar results. Keep the generated configuration independent of standalone profiles.
- [x] Recheck the corpus. Expect 4 accepted, 76 rejected with index counts 60, 10, 6. Run `(cd examples && java -cp "$TLA2TOOLS_JAR" tlc2.TLC -config Delivery.cfg Delivery)`. Expect 4 distinct states and no safety violation.
- [x] Commit the model, tests and verified fixes by path.

### Task 2: Publish the verified developer walkthrough

**Files**  Modify `README.md`, `docs/runtime.md` and `docs/implementation-plan.md`.

**Interfaces**  Consume the delivery model and reference test from Task 1. Produce a public walkthrough and a gate record linked to reproducible evidence.

- [x] Check the README for the missing workflow and branching diagrams. Verify the documented CLI and field names against the examples.
- [x] Show how observations reach TLC and how callback and retry orders merge. Include a text explanation, expected outcomes, limitations and install/test commands.
- [x] Check local Markdown links and both diagrams. Run `.venv/bin/pytest -q -W error --tb=short`. Expect zero failures or skips with extras installed.
- [x] Record the tested revision, model, bounds, outcomes and commands. Mark only verified checklist items and commit docs by path.

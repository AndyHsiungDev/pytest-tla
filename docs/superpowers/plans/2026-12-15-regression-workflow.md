# Regression Workflow Implementation Plan

> **For agentic workers**  Use superpowers:executing-plans for native execution. Track each gate in the linked specification.

**Goal**  Complete phases 2 through 7 with independently reproducible verification.

**Architecture**  Reuse the strict trace checker and keep framework integration in fixtures. Add standalone modules for mutation evidence, bounded coverage, replay and change analysis.

**Tech Stack**  Python 3.11+, pytest 8+, TLA+ tools 1.7.4, optional Django, FastAPI and Hypothesis.

**Spec**  [Approved phase gates](../../implementation-plan.md)

## Global Constraints

- Follow gates A through D in order. Tests and negative controls precede changes.
- Preserve strict one-step matching, external service isolation and per-input fault controls.
- Do not rely on collection alone for an inventory. Unknown results cannot pass.
- Run the complete suite with warnings treated as errors at each exit.

## Review Focus

- An exception after acceptance must expose rollback to a separate reader.
- Infrastructure failure must never kill a mutant.
- Merged histories cannot be credited as distinct witnessed actions.
- A replay must not depend on hidden state from another example.
- A PR removing the last binding must not pass on zero selected tests.

---

### Task 1: Django transaction boundaries

**Files**  examples/Recovery.tla, examples/Recovery.cfg, examples/test_django_recovery.py, src/pytest_tlaplus/plugin.py

**Interfaces**  Recorder.transaction(snapshot) observes terminal transaction outcomes. Use an independent SQLite file reader and explicit remote acceptance during an uncommitted Django atomic block.

- [x] Reproduce the preceding exit and implement acceptance checks. test_recovery: assert visible counts == [0, 0, 0, 1, 1] across rollback and redelivery. Drop the decision at observation 4. Prove successful commit separately and restore watches.
- [x] Run `.venv/bin/pytest -q examples/test_django_recovery.py` and demonstrate the targeted failure.
- [x] Implement the missing behavior and verify the specific gate in phase 2.
- [x] Run `.venv/bin/pytest -q -W error` with extras installed. Require all checks to pass.
- [x] Commit the verified change by path and record evidence before advancing.

### Task 2: Paired mutations

**Files**  src/pytest_tlaplus/mutations.py, tests/test_mutations.py, examples/test_decision_audit.py

**Interfaces**  audit_mutations(contract, scenario, invariant, mutant, run) returns separate control, model, implementation and observer records. Use ordinary TLC for the model and Contract.check for observed challenges.

- [x] Reproduce the preceding exit and implement acceptance checks. test_three_layers: assert named model failure, expected mismatch index and observer evidence. Fail closed on bad tool result and retain a survivor.
- [x] Run `.venv/bin/pytest -q tests/test_mutations.py` and demonstrate the targeted failure.
- [x] Implement the missing behavior and verify the specific gate in phase 3.
- [x] Run `.venv/bin/pytest -q -W error` with extras installed. Require all checks to pass.
- [x] Commit the verified change by path and record evidence before advancing.

### Task 3: Bounded coverage

**Files**  src/pytest_tlaplus/coverage.py, tests/test_coverage.py

**Interfaces**  Finite labelled paths with projected samples define targets. Aggregate evidence by node ID. JSON exposes observed, possible, missing, unreachable and unresolved.

- [x] Reproduce the preceding exit and implement acceptance checks. test_orders: assert one of two schedules, four states with both paths. Ambiguous projections and incomplete exploration earn no false credit.
- [x] Run `.venv/bin/pytest -q tests/test_coverage.py` and demonstrate the targeted failure.
- [x] Implement the missing behavior and verify the specific gate in phase 4.
- [x] Run `.venv/bin/pytest -q -W error` with extras installed. Require all checks to pass.
- [x] Commit the verified change by path and record evidence before advancing.

### Task 4: Generation and replay

**Files**  src/pytest_tlaplus/replay.py, tests/test_replay.py, examples, pyproject.toml

**Interfaces**  Use a bounded TLC path inventory for commands. replay starts from a fresh driver. Save the minimal failing command and payload list for deterministic replay. Keep Hypothesis and solver dependencies optional.

- [x] Reproduce the preceding exit and implement acceptance checks. test_replay: both orders healthy, callback-first fault fails twice at step 3. Reject unsupported and infeasible orders. Check shrink and per-example reset.
- [x] Run `.venv/bin/pytest -q tests/test_replay.py` and demonstrate the targeted failure.
- [x] Implement the missing behavior and verify the specific gate in phase 5.
- [x] Run `.venv/bin/pytest -q -W error` with extras installed. Require all checks to pass.
- [x] Commit the verified change by path and record evidence before advancing.

### Task 5: PR enforcement

**Files**  src/pytest_tlaplus/impact.py, tests/test_impact.py, .github/workflows

**Interfaces**  Read base and head trees and a versioned inventory. Compare writer candidates, model and test coverage. Save selection and revision evidence as JSON. Reject empty or weakened obligations.

- [x] Reproduce the preceding exit and implement acceptance checks. test_changes: require checks on edits, flag a bulk writer in a new file or a deleted binding and leave an unrelated documentation edit clear.
- [x] Run `.venv/bin/pytest -q tests/test_impact.py` and demonstrate the targeted failure.
- [x] Implement the missing behavior and verify the specific gate in phase 6.
- [x] Run `.venv/bin/pytest -q -W error` with extras installed. Require all checks to pass.
- [x] Commit the verified change by path and record evidence before advancing.

### Task 6: Framework parity and walkthrough

**Files**  examples/test_fastapi_recovery.py, README.md, docs/implementation-plan.md

**Interfaces**  Use the same recovery model and controls over persistent async requests. Await cancellation and background completion. Package and smoke test the public interface.

- [x] Reproduce the preceding exit and implement acceptance checks. test_recovery: compare normalized snapshots, fault step 4 and no leaked background work against Django. Verify wheel without extras.
- [x] Run `.venv/bin/pytest -q examples/test_fastapi_recovery.py` and demonstrate the targeted failure.
- [x] Implement the missing behavior and verify the specific gate in phase 7.
- [x] Run `.venv/bin/pytest -q -W error` with extras installed. Require all checks to pass.
- [x] Commit the verified change by path and record evidence before advancing.

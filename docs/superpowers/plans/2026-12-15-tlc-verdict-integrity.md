# TLC verdict integrity

This follow-up protects the existing trace, mutation and coverage gates in
[the seven-phase plan](../../implementation-plan.md). Public contract,
mutation and coverage interfaces remain unchanged.

- [x] Reproduce all 172 baseline checks on `9a23f60` and remove only the final
  TLC timing line in a temporary Java launcher. Confirm the resulting
  incomplete matches, mismatches and coverage still pass on the baseline.
- [x] Test truncated and contradictory transcripts using actual TLC output
  through the existing interfaces. Keep positive controls and the 80 histories.
- [x] Concentrate workspace handling, invocation and evidence checks in
  one internal TLC adapter. Preserve the different meanings of exit 12.
- [x] Verify the focused tests, the launcher reproduction, the full suite
  with PR reporting and the built wheel. Record the results.

## Evidence

On 2026-12-15, the first run against the merged checkout detected 11
failures in 14 new tests. Two more tests reproduced a partial timing line
and an inconsistent depth. All 55 focused checks then passed. The temporary
launcher that removed the last line now caused `ToolError` for a trace match,
a mismatch and a graph dump.

Independent review and a separate model with three choices leading to one
initial state exposed six more failing cases. At `08496bb` all six passed.
The adapter accounts for both generated and distinct initials. It rejects
impossible search depths, excessive queue counts and state headers without
assignments. The supported output format remains TLC 1.7.4.

From the repository root with the original Java and jar settings, the first
command passed 194 tests on Python 3.15.2 with no PR gaps. The second passed
62 tests in a clean Python 3.13.5 environment with the built wheel and pytest
only, including pytest's own dependencies.

```sh
.venv/bin/pytest -q -W error --tb=short --tla-base 9a23f60 --tla-report=impact.json
python -m pytest -q -W error tests/test_tlc_evidence.py tests/test_mutations.py tests/test_coverage.py tests/test_contract.py examples/test_approval.py
```

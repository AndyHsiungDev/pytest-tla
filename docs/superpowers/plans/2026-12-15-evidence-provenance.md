# Evidence provenance implementation plan

**Goal** Keep verified histories attached to the model revision and projection that produced them.

**Spec** [After the seven phases](../../implementation-plan.md#after-the-seven-phases)

## Global Constraints

- Preserve direct coverage for fresh traces, standalone pytest use and the independent Git inventory.
- Use the invocation directory as the base for model paths. Compare exact file bytes and ordered fields and invariants.
- Run negative controls before changing the library. Recheck the suite and isolated wheel.

## Review Focus

- Identical rows from different model revisions cannot earn the same coverage.
- Fault runs cannot stand in for healthy controls or required writer observations.
- Missing or malformed provenance must fail closed. Coverage must explain rejected records.
- A checked-out model can differ from the Git head even when the Python tests pass.

### Task 1: Share model identity between pytest, coverage and Git checks

**Files**  src/pytest_tlaplus/{_evidence,plugin,coverage,impact}.py, tests/test_{provenance,impact}.py, docs/regression.md and README.md.

**Interfaces**  Export a SHA-256 digest alongside model, fields and invariants for each verified node. Compare these facts in both consumers. Use `Inventory.report_evidence(run)` on a decoded pytest report. Keep `Inventory.report(traces)` for direct replay.

- [x] Reproduce the previous suite. Collect genuine pytest output from two Approval revisions with identical rows. Retain a matched control, exclude the other revision, malformed metadata, a changed projection and faults.
- [x] Run `.venv/bin/pytest -q tests/test_provenance.py tests/test_impact.py`. Observe missing provenance and a false pass against a dirty model.
- [x] Implement shared eligibility checks and rerun focused tests. Check deletion, required writers, projection changes, stale reports and independent Git comparisons.
- [x] Update the developer walkthrough and run it. Verify installed wheel without optional dependencies.
- [x] Commit by path and run `.venv/bin/pytest -q -W error --tla-base 666cbfb --tla-report=impact.json`. Record the full result and review independently.

## Verification

The baseline at `666cbfb` passed 194 tests. Before implementation, the PR
gate accepted an uncommitted model edit and credited a stale control as a
writer witness. The export lacked a per-test digest. A separate wrapper
fixture showed that changing only an imported model could also leave
stale evidence eligible.

The first implementation passed 205 tests. Independent review found that
a missing TLC parsing line could hide an import. Three transcript tests
reproduced the issue before the fix. At `3fe23ed`, all 208 tests passed on
Python 3.15.2 with warnings treated as errors, Java 25 and TLC 1.7.4. The
PR check against `666cbfb` found no gaps. A Python 3.13.5 wheel installation
without extras passed 64 focused checks.

```sh
.venv/bin/pytest -q -W error --tb=short --tla-base 666cbfb --tla-report=impact.json
python -m pytest -q -W error tests/test_provenance.py tests/test_impact.py tests/test_contract.py tests/test_coverage.py examples/test_approval.py
```

The [walkthrough](../../regression.md#count-verified-histories-from-pytest)
credited the healthy approval and excluded both fault challenges. An
additional mixed run of nine tests credited one healthy approval and
four recovery controls under their respective models.

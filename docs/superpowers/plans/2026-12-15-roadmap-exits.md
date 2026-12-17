# Verification gates for the remaining roadmap

Use the [implementation plan](../../implementation-plan.md) sequence for each
extension. The exit of one extension supplies the baseline for the next.
Run the complete suite with warnings as errors and inspect the PR report.
Use the project's Java 25 and TLA+ tools 1.7.4 settings with the examples
and generation extras installed.

## 1. Generated examples

Exercise the pytest marker, fixture, report, coverage and independent PR
assessment. Delivery permits exactly two complete orders with one write.
One pytest invocation must verify both independently, with separate snapshots,
watch lifetimes, writer paths and coverage witnesses. A second write in the
callback-first order must fail at observation 3 inside Hypothesis so it can
shrink. Two separate one-row examples cannot supply each other's evidence.
A failed invocation exports no examples. Check per-example fault challenges
and reject missing or stale evidence. Replay the saved minimal failure twice.

## 2. Competing withdrawals

Use two withdrawal IDs, each requesting 7 from the same balance of 10.
Enumerate all orders respecting each read before its settlement. Require one
successful debit, one refusal and a balance of 3. Test a stale authorization
when both read 10. Reject an incorrect transaction ID, a skipped required
event and an unapproved repeat. Compare strict checkpoints with explicitly
bounded internal actions and explicit stuttering. Include the existing remote
acceptance, rollback, recovery and duplicate delivery checks.

## 3. Scale

Time JVM startup, TLC search and Python recording separately. Compare isolated
and batched checks on all 80 two- and three-observation Delivery histories
against the independent prefix table. Require identical first mismatch
positions, including the invalid starts. Verify malformed evidence and tool
failures cannot become matches. Record the commands, sample counts, tool
versions and measured costs. Keep the default checker isolated.

## Reproduction and results

Started from clean `e3b0ab3`. The source environment used Python 3.15.2,
pytest 9.2.0, Hypothesis 6.174.0 and Temurin 25.0.5. The no-extras wheel
checks used Python 3.13.5 and pytest 8.4.2. Use an empty temporary directory
in `WORK`, an absolute `TLA2TOOLS_JAR` for 1.7.4 and Java 25 on PATH. TLC
requires a local RMI socket.

```sh
export JAVA_TOOL_OPTIONS='-XX:TieredStopAtLevel=1 -Xmx512m'
(cd examples && java -cp "$TLA2TOOLS_JAR" tlc2.TLC -config Approval.cfg Approval)
.venv/bin/pytest -q -W error --tb=short --tla-base 666cbfb --tla-report="$WORK/baseline.json"
.venv/bin/pytest -q -W error --tb=short tests/test_generated.py tests/test_impact.py -k generated
.venv/bin/pytest -q -W error --tb=short --tla-base 666cbfb --tla-report="$WORK/generation.json"
```

### Generated examples

The previous exit passed 212 tests with 12 histories, no inventory gaps,
two standalone Approval states and 91 installed-wheel checks. The six new
[acceptance checks](../../../tests/test_generated.py) and
[PR checks](../../../tests/test_impact.py) failed on the original plugin.
It joined the two orders and rejected observation 4. Two separate one-row
examples passed as a single legal step. The control for payload 8 falsely
covered a challenge for 7. The PR check could not read grouped evidence.

The focused checks then passed. A duplicate write shrank to payload 7 and
failed at observation 3. A surviving fault and unpaired inputs each failed
their session. A separate plain-test regression detected a recorder looked
up too early for dynamic fixture requests. It now resolves at verification.

The source exit passed 220 tests. The original 12 verified histories were
unchanged. The [example](../../../examples/test_generated_delivery.py)
added five histories covering both schedules. A temporary Git comparison
of all 14 changed files against `e3b0ab3` reported no gaps. The installed
wheel passed 93 checks without Hypothesis or framework extras.

### Competing withdrawals

The generation exit established the baseline. [Withdrawals](../../../examples/Withdrawals.tla)
uses `event`, `balance`, `a` and `b` with `Conserved`. Direct TLC found
13 states in four steps and all six expected orders. A two-client SQLite
probe with two unconditional debits produced −4. The existing strict checker
rejected that history at observation 5. It rejected the legal history with
both reads omitted at observation 2. These results established the defect
and the strict limitation independently of the missing driver and checkpoint
method.

```sh
(cd examples && java -cp "$TLA2TOOLS_JAR" tlc2.TLC -config Withdrawals.cfg Withdrawals)
.venv/bin/pytest -q -W error --tb=short tests/test_checkpoints.py examples/test_withdrawals.py --tla-report="$WORK/withdrawal-focused.json"
.venv/bin/pytest -q -W error --tb=short --tla-base 666cbfb --tla-report="$WORK/withdrawals.json"
```

All 21 focused checks passed. The four overlapping stale-quote challenges
failed at the expected step. Stale quotes made no difference in either
serial order. The [walkthrough](../../regression.md#competing-withdrawals)
covered 13 states, four actions, 16 transitions and six schedules, excluding
all four fault runs. Allowing two hidden reads retained both explanations.
A bound of one rejected the history. A changed stutter, missing settlement,
wrong ID and lost debit each failed. An incomplete inventory raised a tool
error.

The full suite passed 241 tests. All 29 histories under 25 nodes passed
inventory review on a temporary snapshot against `e3b0ab3`. The installed
wheel passed the same 21 focused withdrawal checks.

### Scale

The withdrawal exit supplied the baseline. The [benchmark checks](../../../tests/test_benchmark.py)
confirmed that one complete graph already classified all 80 histories.
Mutating Retry to prohibit a preceding callback rejected `SCB` at observation
3. The original standalone output rounded the entire run to `00s` and
provided no JVM creation time. This established the timing gap separately
from the absent measurement interface.

```sh
.venv/bin/pytest -q -W error --tb=short tests/test_benchmark.py
.venv/bin/python -m examples.benchmark > "$WORK/benchmark.json"
.venv/bin/pytest -q -W error --tb=short --tla-base 666cbfb --tla-report="$WORK/final.json"
```

All five focused checks passed. A malformed model and disabled JVM timing
logs each raised a tool error. The full comparison checked both verdict
maps against the independent prefix table and validated all 81 launches.
See [the measurements and verification script](../../bounded-search.md#timing-isolated-and-batched-checks).
The isolated run took 65.887 seconds. The batch run took 0.754 seconds.

### Installed wheel and prior gates

The wheel checks use Python 3.13.5. Save the first Python block from the
[README](../../../README.md) as `$WORK/test_readme.py` beside
`$WORK/Approval.tla`. Use the same versions of Java and TLC as above.

```sh
uv build --wheel --no-build-isolation --python .venv/bin/python --out-dir "$WORK/final-dist"
uv venv --no-project --python 3.13 "$WORK/py313"
uv pip install --python "$WORK/py313/bin/python" pytest==8.4.2 "$WORK"/final-dist/*.whl
"$WORK/py313/bin/python" -m pytest -q -W error --tb=short tests/test_obligations.py tests/test_plugin.py tests/test_provenance.py tests/test_impact.py tests/test_contract.py tests/test_coverage.py examples/test_approval.py examples/test_decision_audit.py tests/test_checkpoints.py tests/test_benchmark.py examples/test_withdrawals.py "$WORK/test_readme.py"
uv venv --no-project --python 3.13 "$WORK/generated313"
uv pip install --python "$WORK/generated313/bin/python" pytest==8.4.2 hypothesis==6.174.0 "$WORK"/final-dist/*.whl
"$WORK/generated313/bin/python" -m pytest -q -W error --tb=short tests/test_generated.py examples/test_generated_delivery.py tests/test_replay.py
```

The clean wheel passed 120 tests without extras, including the README
example. Both README diagrams rendered with accessible labels. Repeating
`.venv/bin/python -m examples.compare` with Apalache 0.63.0 and Z3 5.5.0
confirmed both schedules and exposed the callback-first failure at
observation 3 for all four generators.

The wheel with the generation extra passed 11 further checks on pytest 8.
The full Python 3.15.2 source suite passed all 246 tests with warnings
treated as errors. All library modules in the wheel matched source bytes.
The three extensions were verified as successive working-tree changes
to `e3b0ab3`. For Git review, commit a copy of the changed tree in a
temporary local clone and run the following from that checkout, with
`WORK` pointing to the same reports.

```python
import json
import os
from pathlib import Path
from pytest_tlaplus.impact import assess

work = Path(os.environ["WORK"])
baseline = json.loads((work / "baseline.json").read_text())
run = json.loads((work / "final.json").read_text())
assert run["exitstatus"] == 0 and not run["gaps"]
assert all(run["evidence"][k] == v for k, v in baseline["evidence"].items())
review = assess(Path.cwd(), "e3b0ab3", "HEAD", run["evidence"])
assert review["decision"] == "checked" and not review["gaps"]
assert len(review["selected"]) == 3
```

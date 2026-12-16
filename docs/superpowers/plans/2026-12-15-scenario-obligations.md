# Scenario obligations

[Implementation priority](../../implementation-plan.md#after-the-seven-phases)

Give each selected pytest input its own control and declared faults. Use the
same cases for verification, terminal results and the session gate. Preserve
the independent Git inventory so it can still detect deleted bindings.

## Acceptance checks

Exercise the [pytest marker and fixture](../../../tests/test_obligations.py)
through pytest subprocesses. Check process status, terminal output and
`--tla-report`. The Approval model projects `status` and `decided` and
requires `DecisionRecorded`. The control takes one step from pending and
undecided to approved and decided. Dropping the decision must produce a
mismatch at observation 2. Use two equal, unhashable inputs with distinct
pytest IDs.

| Selection | Verified calls | Missing cases | Exit |
| --- | --- | --- | --- |
| Both inputs | Four | None | 0 |
| Only the second input | Two | None | 0 |
| First control and second fault by node ID | Two | First fault and second control | 1 |
| Collect only controls | None | No gate | 0 |

On the original plugin at `f638867`, all four calls passed but the first
run reported four missing cases. Selecting the second input alone reported
two missing cases. Selecting opposite halves failed as expected but the
diagnostics gave unrelated parameter indices. Collection alone succeeded.

## Reproduction

Use Java 25 on PATH, TLA+ tools 1.7.4 in `TLA2TOOLS_JAR` and a temporary
directory in `WORK`. The full suite uses the examples and generation extras.

```sh
export JAVA_TOOL_OPTIONS='-XX:TieredStopAtLevel=1 -Xmx512m'
(cd examples && java -cp "$TLA2TOOLS_JAR" tlc2.TLC -config Approval.cfg Approval)
.venv/bin/pytest -q -W error --tb=short --tla-base 666cbfb --tla-report="$WORK/verified-baseline.json"
.venv/bin/pytest -q -W error --tb=short tests/test_obligations.py -k "each_selected_input or opposite_halves or collection_only"
```

## Verification

The clean baseline at `f638867` passed 208 tests on Python 3.15.2 and
pytest 9.2.0. Standalone TLC explored two Approval states with no errors.
TLC needs a local Java RMI socket. A sandbox that denied the socket produced
a tool error, so all verdicts above were reproduced with the socket available.

The four acceptance checks passed after the change. In a separate run,
the approval audit used two equal fixture values, two equal test inputs
and reversed collection order. All 12 calls passed. Omitting just
`hide_decision` from one selected pair of inputs left exactly that case
missing. The two selected calls passed and the session exited with status 1.

An isolated wheel on Python 3.13.5 with pytest 8.4.2 and no extras passed
91 checks. The Git comparison needs a committed tree. A temporary local
checkout with the changes committed selected all three approval nodes
against `f638867` and reported no gaps.

```sh
uv venv --no-project --python 3.13 "$WORK/py313"
uv pip install --python "$WORK/py313/bin/python" pytest==8.4.2
uv build --wheel --no-build-isolation --python .venv/bin/python --out-dir "$WORK/dist"
uv pip install --python "$WORK/py313/bin/python" --no-deps "$WORK"/dist/*.whl
"$WORK/py313/bin/python" -m pytest -q -W error --tb=short tests/test_obligations.py tests/test_plugin.py tests/test_provenance.py tests/test_impact.py tests/test_contract.py tests/test_coverage.py examples/test_approval.py examples/test_decision_audit.py
# From a checkout with the change committed
"$WORK/py313/bin/python" -m pytest -q -W error --tb=short examples/test_decision_audit.py --tla-base f638867 --tla-report="$WORK/review.json"
```

The full source suite passed 212 tests with warnings treated as errors on
Python 3.15.2 and pytest 9.2.0. All 12 exported histories matched the
baseline and the inventory reported no gaps.

```sh
.venv/bin/pytest -q -W error --tb=short --tla-base 666cbfb --tla-report="$WORK/impact.json"
```

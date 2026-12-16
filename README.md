# pytest-tla

Lightweight formal verification for pytest. Check whether a test's **observed
behavior is allowed by a TLA+ model**. Start with one fixture and one marked
test. The plugin depends only on pytest and runs the TLC model checker through Java.

Suppose an approval endpoint returns success but never saves the decision.
An assertion on the response still passes. With pytest-tla, a fixture also
observes the stored decision. If the model requires a decision for every
approval, pytest reports the first observation it cannot explain.

[Install](https://github.com/AndyHsiungDev/pytest-tla#install) · [Quickstart](https://github.com/AndyHsiungDev/pytest-tla#quickstart) · [Python](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_approval.py) · [Django](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_django.py) · [FastAPI](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_fastapi.py) · [How validation works](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/runtime.md)

[Example guide](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/README.md) · [Limitations](https://github.com/AndyHsiungDev/pytest-tla#limitations) · [Contributions](https://github.com/AndyHsiungDev/pytest-tla#contributions)

## How it works

<img src="docs/images/how-it-works.png" width="770" alt="From a pytest test to a trace verdict. The recorder captures application state. TLC checks whether one model path explains all observations.">

You supply a model, a mapping from application state to model fields and
the operations to exercise. The plugin keeps your normal assertions. After
the test body succeeds, it asks TLC to find **one consistent path** through
all snapshots. A checker error fails the test separately from a mismatch.

Running TLC on the standalone model answers a different question. It checks
whether a rule can fail anywhere within the model's configured bounds.
A passing pytest trace covers the execution you actually observed.

## Install

pytest-tla needs Python 3.11+, pytest 8+, Java on `PATH` and a local
[`tla2tools.jar`](https://github.com/tlaplus/tlaplus/releases/tag/v1.7.4).
Use TLA+ tools 1.7.4 to match the output parser. CI uses Java 25.
Download the jar from the linked release and set its absolute path in the
shell where you run pytest.

```sh
export TLA2TOOLS_JAR=/absolute/path/to/tla2tools.jar
java -version
```

From the repository root, create a virtual environment and install the plugin.
On macOS or Linux, run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

Once the alpha is published on PyPI, use
`python -m pip install pytest-tla` instead. Pytest discovers the plugin
automatically. Unmarked tests need no Java process.

## Quickstart

Save the following two files in the same directory. No web framework or
database is needed. The model starts with a pending request. Its only action
approves the request and records a decision in the same step.

**`Approval.tla`**

```tla
-------------------------- MODULE Approval --------------------------
VARIABLES status, decided

Init == /\ status = "pending"
        /\ decided = FALSE

Approve == /\ status = "pending"
           /\ status' = "approved"
           /\ decided' = TRUE

Next == Approve

DecisionRecorded == status = "approved" => decided
=====================================================================
```

**`test_approval.py`**

```python
from pathlib import Path

import pytest

from pytest_tla import Contract

approval = Contract(
    Path(__file__).with_name("Approval.tla"),
    fields=("status", "decided"),
    invariants=("DecisionRecorded",),
)


class Request:
    def __init__(self):
        self.status = "pending"
        self.decision = None

    def approve(self, actor):
        self.decision = actor
        self.status = "approved"


@pytest.fixture
def pending_request(tla):
    item = Request()

    def snapshot():
        return {"status": item.status, "decided": item.decision is not None}

    tla.watch(item, "approve", snapshot)
    return item


@pytest.mark.tla(approval)
def test_approve(pending_request):
    pending_request.approve("alice")
    assert pending_request.status == "approved"
```

Run `python -m pytest -q test_approval.py`. Expect one passing test.
Now remove `self.decision = actor` and rerun. The status assertion still passes,
but observation 2 has `status="approved"` and `decided=False`. Expect
`TraceMismatch: Approval: no matching TLA+ path at observation 2`.
Restore the line to make the test pass again.

## Add observations to an existing fixture

See [the complete unit test](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_approval.py) and
[its model](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/Approval.tla). The same contract works with a
[Django ORM transaction](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_django.py) and an
[async FastAPI request](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_fastapi.py).

`tla.watch` captures the initial snapshot once and another after each successful
return, including an awaited coroutine. The patch lasts for the test. For
explicit checkpoints, use `tla.observe(status="pending", decided=False)` and
repeat after each modeled step. For a previously collected sequence, call
`approval.check(rows)` directly.

The plugin checks one contract after a successful test call, before teardown.
For a [Hypothesis test](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/regression.md#check-generated-examples), it
checks each example before returning control to Hypothesis.

## Framework examples

From the repository root with the jar configured, run

```sh
python -m pip install -e '.[examples,generation]'
python -m pytest -q examples/test_fastapi.py examples/test_django.py
```

Both tests use the same model. FastAPI reads in-memory state after an HTTP
request. Django reloads a row after an atomic operation. The snapshot function
keeps database details out of the contract. See the [example guide](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/README.md)
for adapting this pattern and checking the model independently.

## Verify a regression test

Run `python -m pytest -q examples/test_decision_audit.py` to exercise one
[approval test](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_decision_audit.py) three ways. The healthy
control must reach approval. Two separate runs suppress the decision write
and hide the decision from the observer. The original status assertion still
passes in all three runs.

```text
PASS     Approval / approve / control        test_approve[control]
PASS     Approval / approve / drop_write     test_approve[drop_write]
PASS     Approval / approve / hide_decision  test_approve[hide_decision]
```

A control passes when TLC accepts the history, the scenario activates and
every fault predicate is false.
A fault earns a pass only when its evidence predicate matches and TLC rejects
the trace at the declared observation. A missed, skipped or surviving obligation
fails the session. See [scenario and fault obligations](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/obligations.md)
for the interface, selection rules and expected failures.

## Why event order matters

A callback and a retry both try to save the same decision. Either can arrive
first. The second operation should leave the write count at one.

<img src="docs/images/event-order.png" width="717" alt="Two schedules for one decision. Either event can go first. Both healthy paths merge after one write. A faulty retry after a callback writes twice.">

In the [bounded search experiment](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/bounded-search.md), a faulty retry
always wrote again. Only the callback-first schedule exposed it.

| Order | Healthy writes | Faulty writes | Verdict on the faulty trace |
| --- | --- | --- | --- |
| Callback then retry | 0 → 1 → 1 | 0 → 1 → 2 | Rejected at observation 3 |
| Retry then callback | 0 → 1 → 1 | 0 → 1 → 1 | Accepted |

The [delivery model](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/Delivery.tla) has four reachable states.
The [reference tests](https://github.com/AndyHsiungDev/pytest-tla/blob/main/tests/test_delivery.py) check every sequence of two
or three snapshots drawn from those states. Four of the 80 sequences are
legal. The two-write outcome comes from a separate injected
defect outside that four-state set.

## Regression workflow

1. **Check the model.** Choose finite bounds and run standalone TLC.
2. **Choose cases.** Turn model actions into test inputs. Keep distinct event
   orders even when they reach the same final state.
3. **Exercise the implementation.** Start each case with fresh state and
   observe actual effects at the boundaries defined by the contract.
4. **Check the trace.** Confirm the entire history is legal and the intended
   scenario occurred.
5. **Challenge the test.** Inject one applicable fault at a time. Keep each
   revealing input and event order as a deterministic regression case.

## Use the regression library

| Goal | Start here |
| --- | --- |
| Check durable recovery after rollback or cancellation | [Django](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_django_recovery.py) and [FastAPI](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_fastapi_recovery.py) share [one model](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/Recovery.tla) |
| Race two withdrawals against one balance | [Replay the six SQLite schedules](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_withdrawals.py) and [check sparse observations](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/regression.md#competing-withdrawals) |
| Check whether a test catches a defect | [Pair model, implementation and observer mutations](https://github.com/AndyHsiungDev/pytest-tla/blob/main/tests/test_mutations.py) |
| Check a saved pytest report against a model revision | [Match model hashes and projections before counting coverage](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/regression.md#count-verified-histories-from-pytest) |
| Find a missing schedule | [Count bounded TLC paths and ambiguous projections](https://github.com/AndyHsiungDev/pytest-tla/blob/main/tests/test_coverage.py) |
| Reproduce an order-sensitive failure | [Replay saved commands and shrink payloads with Hypothesis](https://github.com/AndyHsiungDev/pytest-tla/blob/main/tests/test_replay.py) |
| Check every Hypothesis example separately | [Generate callback and retry orders](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/test_generated_delivery.py) and [read the report](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/regression.md#check-generated-examples) |
| Measure the cost of trace verification | [Compare JVM startup, search and recorder costs](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/bounded-search.md#timing-isolated-and-batched-checks) |
| Require selected tests and flag new writers on PRs | [Inventory](https://github.com/AndyHsiungDev/pytest-tla/blob/main/pytest-tla.toml) and [GitHub Actions example](https://github.com/AndyHsiungDev/pytest-tla/blob/main/.github/workflows/regression.yml) |

See the [developer walkthrough](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/regression.md) for runnable coverage
and PR checks. The sample inventory protects the approval example. A real
project must map its own writers and bindings. Writer discovery is heuristic.

TLC checks every replay. [The solver comparison](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/bounded-search.md#reproducing-the-comparison)
uses optional Apalache and Z3 to generate candidate orders. Both found the
same two orders as direct enumeration. You can replay the
[saved failure](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/replay.json) without installing either solver.

## Limitations

- **Scope of the result.** A passing trace establishes that one model path
  explains the observations. It cannot prove correctness for untested inputs,
  other schedules, hidden side effects or eventual progress. An incomplete
  model or an observer that misses a write can hide a defect.
- **Timing.** The marker needs an initial observation and one `Next` step per
  subsequent observation. Raised calls have no automatic post-call snapshot.
  Join background work before the test returns. For sparse histories use
  [offline checkpoints](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/regression.md#competing-withdrawals).
- **Model and values.** Use a trusted model with `Init` and `Next`. The plugin
  generates its own configuration and ignores standalone `.cfg` files.
  Project values to booleans, small integers or printable ASCII strings.
- **Cost.** Each trace starts a JVM. Large searches and generated cases can
  slow down a suite. A timeout or unexpected TLC output raises `ToolError`
  and leaves the trace unresolved.

## Contributions

Bug reports, small reproductions, documentation fixes and examples using
other storage backends are welcome. See [CONTRIBUTING.md](https://github.com/AndyHsiungDev/pytest-tla/blob/main/CONTRIBUTING.md)
for local setup, test commands and pull request guidance. Released under the
[MIT license](https://github.com/AndyHsiungDev/pytest-tla/blob/main/LICENSE).

## Further reading

- [Trace verification glossary](https://github.com/AndyHsiungDev/pytest-tla/blob/main/CONTEXT.md)
- [Runtime semantics and limitations](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/runtime.md)
- [Verification contract options and worked example](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/verification-contracts.md)
- [PR workflow, coverage, research and roadmap](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/roadmap.md)

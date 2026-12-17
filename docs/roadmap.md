# From one pytest trace to PR verification

## Current scope

A test drives real code. A fixture records selected facts. TLC searches for a
single permitted path through those observations. The same checker works with
plain Python, Django and FastAPI. [Scenario and fault obligations](obligations.md)
now gate selected tests on healthy controls and known defects. The terminal
summary links each result to a pytest case. The [regression walkthrough](regression.md)
shows the bounded coverage, replay and Git checks available today. The wider
adoption goals below still require application-specific integration.

## Five questions for a change

| Question | Evidence to collect |
| --- | --- |
| Does the design satisfy its properties? | Ordinary TLC run per bounded model profile, with explicit assumptions and expected verdicts |
| Does the implementation conform? | Ordered observations, projection version and trace verdict |
| Would the test detect a regression? | Positive controls and matched model, Python and observation mutations |
| Which behavior was exercised? | Reachable obligations with a witness test or an explicit gap |
| What changed? | Diff of the model, observation code, entry points, writers, environment and evidence |

## Adopting an existing application

1. Pick one invariant and inventory all writes to its state. Start from API
   routes, services, workers, callbacks, management commands and repair jobs.
   Combine static references with test-time observations. Include bulk writes,
   direct SQL and other services in the review.
2. Classify each path as modeled, explicitly excluded with a reason, or unknown.
   Record the reviewed revision. Keep unknowns visible even when all tests pass.
3. Attach snapshots to existing tests. Exercise a user-visible failure with
   the real persistence layer and a controllable external service. Show that a
   mutation is detected before requiring this check on PRs.

## Proposed PR behavior

- **Changed path.** Resolve affected properties and scenarios from the diff.
  Rerun affected checks and controls. Widen selection if dependency resolution
  is uncertain. Never interpret zero selected tests as a successful check.
- **New path.** Flag a new writer of protected state even if the changed file
  is outside the original inventory. Require a mapping and a witness or an
  explicit reviewed exclusion. Dynamic execution alone cannot discover unrun paths.
- **Changed specification.** Review changes to bounds, disabled faults, weaker
  guards, dropped observations and exclusions. Replay known legal and illegal
  traces against both revisions. Preserve reasons for known violations.
- **Evidence.** Record the test ID, code revision, model and config hashes,
  projection, tool versions, outcome, relevant schedule and minimized replay.
  Report mismatch, incomplete evidence and tool failure separately.

For example, an admin job that updates an approval directly might never call
the watched service. A passing service test still covers its own execution.
The new writer should trigger a separate review of state ownership.

## Priorities and verification evidence

1. **Coverage.** Report states, actions, transitions, guard outcomes, activated
   invariants, interleavings, faults and killed mutants separately. Use reachable
   obligations under declared bounds. Report ambiguous actions as possible,
   never as witnessed solely because TLC chose one explanation. See the
   [coverage checks](https://github.com/AndyHsiungDev/pytest-tlaplus/blob/main/tests/test_coverage.py) and [mutation audit](https://github.com/AndyHsiungDev/pytest-tlaplus/blob/main/tests/test_mutations.py).
2. **Generation and replay.** Translate a model witness into concrete commands.
   Use Hypothesis for data, retries, schedules and shrinking. Reset application
   state and the trace for every generated example. Persist minimized failures
   as deterministic pytest regressions. The [generated example](regression.md#check-generated-examples)
   records each invocation independently.
3. **Distributed effects.** Reproduce remote acceptance, local rollback,
   callback recovery, duplicate delivery and competing withdrawals. Preserve
   causal order and transaction identity. Explore bounded internal steps
   between checkpoints. Make stuttering explicit to avoid hiding lost writes.
   See [recovery](regression.md#observe-transaction-boundaries) and
   [competing withdrawals](regression.md#competing-withdrawals).
4. **Change analysis.** Compare the writer inventory at base and head. Prove
   the review catches a new bypassing writer in a previously unseen file.
   The [Git fixtures](https://github.com/AndyHsiungDev/pytest-tlaplus/blob/main/tests/test_impact.py) include that change.
5. **Scale.** Measure JVM startup, model search and instrumentation separately.
   Evaluate batching or a long-lived TLC process against isolated runs using
   the same valid and invalid corpus. The [timing comparison](bounded-search.md#timing-isolated-and-batched-checks)
   checks all 80 Delivery histories with both execution modes.

## Prior art

- [Trace validation research](https://arxiv.org/abs/2404.16075) and
  [trace validation tools](https://github.com/tracevalidation/trace_validation_tools)
  inform the constrained search over partial observations.
- [etcd Raft](https://github.com/etcd-io/raft/blob/main/tla/README.md)
  provides an application example of instrumented trace validation.
- [Hypothesis stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html)
  offers command sequences and shrinking.
- [Modelator-py](https://github.com/informalsystems/modelator-py) and
  [Atomkraft](https://github.com/informalsystems/atomkraft) illustrate trace
  interchange and mapping abstract steps to concrete requests.
- [TLA Explorer](https://github.com/ajdavis/tla-explorer) is a candidate for
  interactive successor exploration and replay.

These are research references. The running plugin uses pytest and a local TLC jar.

## Execution order

The [implementation plan](implementation-plan.md) defines the seven phases,
tests to complete first and evidence required before advancing. The
[bounded search experiment](bounded-search.md) shows how two orders reaching
the same model state can distinguish healthy and faulty Python behavior.

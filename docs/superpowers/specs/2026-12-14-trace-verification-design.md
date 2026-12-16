# Phase 1 trace verification and developer guide

An application test can pass while an approval decision disappears. Before
developers rely on the checker, compare its answers with an independent list
of legal histories. Keep the seven [phase gates](../../implementation-plan.md)
and their evidence together. Finish with diagrams in the public README.

## Approaches

The approved approach checks a tiny finite model exhaustively. It catches
false acceptances, false rejections and wrong divergence positions at the cost
of one TLC process per history. Random schedules cover larger domains but can
miss a specific prefix. A second solver would introduce a second encoding
before the reference cases are trustworthy. Both remain phase 5 options.

## Acceptance criteria

Use the [delivery experiment](../../bounded-search.md) with four observable
states. Check all 16 pairs and 64 triples using the public Python contract.
Derive expectations by hand. The only legal histories are start to callback,
start to retry, and those two paths followed by both. First rejection counts
are 60 at sample 1, 10 at sample 2 and 6 at sample 3. Check the hidden-state
and invalid-evidence cases separately. Keep strict one-step semantics.

A missing field is incomplete evidence. A missing entire checkpoint may
look exactly like an illegal jump with the current interface. Do not claim to
diagnose which occurred. Check bad modules, timeouts, unfamiliar output and
unbound constants. Unknown tool results must never validate an injected fault.
Keep full model checks separate. Use explicit TLA+ wrappers for constants.

Record gates A through D and evidence per phase. Leave future gates open.
Show the validation workflow and branching schedule in GitHub-renderable
diagrams with text alternatives and a runnable example. Preserve Python 3.11+,
pytest 8+, TLA+ tools 1.7.4 and optional framework dependencies. No new runtime
dependency or automatic scenario generation in this phase.

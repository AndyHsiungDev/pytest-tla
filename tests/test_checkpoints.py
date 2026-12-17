from pathlib import Path

import pytest

from pytest_tlaplus import Contract, ToolError, TraceMismatch
from pytest_tlaplus.coverage import explore

MODEL = Contract(Path(__file__).parents[1] / "examples/Withdrawals.tla",
                 ("event", "balance", "a", "b"), ("Conserved",))
SERIAL = {
    ("ReadA", "SettleA", "ReadB", "SettleB"),
    ("ReadB", "SettleB", "ReadA", "SettleA"),
}
OVERLAP = {
    ("ReadA", "ReadB", "SettleA", "SettleB"),
    ("ReadB", "ReadA", "SettleA", "SettleB"),
    ("ReadA", "ReadB", "SettleB", "SettleA"),
    ("ReadB", "ReadA", "SettleB", "SettleA"),
}
START = dict(event="start", balance=10, a="new", b="new")
READ_A = dict(START, event="ReadA", a="pending")
READ_B = dict(READ_A, event="ReadB", b="pending")
PAID = dict(event="SettleA", balance=3, a="paid", b="pending")
REFUSED = dict(PAID, event="SettleB", b="refused")
OVERDRAWN = dict(REFUSED, b="paid", balance=-4)
READS = dict(internal_actions=("ReadA", "ReadB"), max_internal_steps=2)


@pytest.fixture(scope="module")
def inventory():
    return explore(MODEL, steps=4)


def test_complete_interleavings_and_stale_authorization(inventory):
    assert inventory.complete
    assert {p.actions for p in inventory.paths} == SERIAL | OVERLAP
    for path in inventory.paths:
        row = path.states[-1]
        assert row["balance"] == 3
        assert (row["a"], row["b"]) == (
            ("paid", "refused") if row["event"] == "SettleB" else ("refused", "paid")
        )
    prefix = [START, READ_A, READ_B, PAID]
    MODEL.check([*prefix, REFUSED])
    with pytest.raises(TraceMismatch) as caught:
        MODEL.check([*prefix, OVERDRAWN])
    assert caught.value.observation == 5


def test_only_named_reads_can_be_internal(inventory):
    rows = [START, PAID, REFUSED]
    with pytest.raises(TraceMismatch) as strict:
        MODEL.check(rows)
    assert strict.value.observation == 2
    matches = inventory.checkpoints(rows, **READS)
    assert {p.actions for p in matches} == {
        ("ReadA", "ReadB", "SettleA", "SettleB"),
        ("ReadB", "ReadA", "SettleA", "SettleB"),
    }
    for settings in ({}, dict(READS, max_internal_steps=1), dict(READS, internal_actions=("ReadA",))):
        with pytest.raises(TraceMismatch) as bounded:
            inventory.checkpoints(rows, **settings)
        assert bounded.value.observation == 2


@pytest.mark.parametrize(("rows", "bad"), [
    ([START, REFUSED], 2),
    ([START, dict(PAID, event="SettleB"), REFUSED], 2),
    ([START, PAID, OVERDRAWN], 3),
    ([START, PAID, PAID, REFUSED], 3),
    ([START, PAID, dict(REFUSED, balance=10)], 3),
])
def test_an_omitted_settlement_bad_identity_or_lost_write_is_visible(inventory, rows, bad):
    with pytest.raises(TraceMismatch) as rejected:
        inventory.checkpoints(rows, **READS)
    assert rejected.value.observation == bad


def test_stutter_requires_an_explicit_position_and_no_change(inventory):
    matches = inventory.checkpoints([START, PAID, PAID, REFUSED], stutter_at=(3,), **READS)
    assert len(matches) == 2
    assert all(len(p.actions) == 4 for p in matches)
    with pytest.raises(TraceMismatch) as rejected:
        inventory.checkpoints([START, PAID, REFUSED], stutter_at=(3,), **READS)
    assert rejected.value.observation == 3


def test_checkpoint_evidence_must_be_complete(inventory):
    with pytest.raises(ToolError, match="incomplete"):
        explore(MODEL, steps=4, limit=1).checkpoints([START, PAID], **READS)
    with pytest.raises(ValueError, match="fields"):
        inventory.checkpoints([START, {"balance": 3}], **READS)
    for invalid in (dict(max_internal_steps=-1), dict(stutter_at=(1,)),
                    dict(stutter_at=(3,)), dict(internal_actions=("Unknown",))):
        with pytest.raises(ValueError):
            inventory.checkpoints([START, PAID], **invalid)

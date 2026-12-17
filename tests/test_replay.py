from pathlib import Path

import pytest

from pytest_tlaplus import TraceMismatch
from pytest_tlaplus.coverage import explore
from pytest_tlaplus.replay import Case, SchedulingError, replay, schedules
from tests.test_coverage import DELIVERY
from examples.delivery import Driver, exposes_duplicate

CORPUS = Path(__file__).parents[1] / "examples/replay.json"
FIRST = ("Callback", "Retry")
SECOND = ("Retry", "Callback")


def defective():
    return Driver(defect=True)


def test_replay():
    inventory = explore(DELIVERY, steps=2)
    orders = schedules(inventory)
    assert orders == (FIRST, SECOND)
    for actions in orders:
        assert replay(DELIVERY, Driver, Case(actions, 7))[-1]["writes"] == 1
    replay(DELIVERY, defective, Case(SECOND, 7))
    for _ in range(2):
        case = Case.load(CORPUS)
        assert case == Case(FIRST, 7)
        assert exposes_duplicate(case)


def test_gaps_and_duplicates():
    inventory = explore(DELIVERY, steps=2)
    inventory.paths.append(inventory.paths[0])
    assert schedules(inventory) == (FIRST, SECOND)
    with pytest.raises(SchedulingError):
        schedules(explore(DELIVERY, steps=2, limit=1))
    for order in [("Retry", "Retry"), ("Unknown",), ("Callback", "Blocked")]:
        with pytest.raises(SchedulingError):
            replay(DELIVERY, Driver, Case(order, 1))


def test_legal_nondeterminism():
    class RacingDriver(Driver):
        def execute(self, action, payload):
            return super().execute("Retry" if action == "Callback" else "Callback", payload)

    assert replay(DELIVERY, RacingDriver, Case(FIRST, 1))[1]["retryDone"]


def test_shrink(tmp_path):
    hypothesis = pytest.importorskip("hypothesis")
    strategies = pytest.importorskip("hypothesis.strategies")

    def duplicate(n):
        return exposes_duplicate(Case(FIRST, n))

    payload = hypothesis.find(
        strategies.integers(0, 12), duplicate,
        settings=hypothesis.settings(derandomize=True, deadline=None, database=None),
    )
    assert payload == 7
    path = tmp_path / "shrunk.json"
    Case(FIRST, payload).save(path)
    assert Case.load(path) == Case.load(CORPUS) == Case(FIRST, 7)


def test_different_failure_at_same_index_is_not_a_duplicate():
    class Missing(Driver):
        def execute(self, action, payload):
            completed = super().execute(action, payload)
            if len(self.done) == 2:
                self.writes = 0
            return completed

    with pytest.raises(TraceMismatch):
        exposes_duplicate(Case.load(CORPUS), Missing)

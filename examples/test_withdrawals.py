"""Explicit transaction schedules for two clients sharing a durable account."""

from dataclasses import replace
from itertools import permutations
from pathlib import Path

import pytest

from pytest_tlaplus import Contract, Fault, Scenario

MODEL = Contract(Path(__file__).with_name("Withdrawals.tla"),
                 ("event", "balance", "a", "b"), ("Conserved",))
ORDERS = [
    order for order in permutations(("ReadA", "SettleA", "ReadB", "SettleB"))
    if order.index("ReadA") < order.index("SettleA")
    and order.index("ReadB") < order.index("SettleB")
]
SERIAL = [order for order in ORDERS if order[1].startswith("Settle")]
OVERLAP = [order for order in ORDERS if order[1].startswith("Read")]


def overlapping(rows):
    return rows[2]["a"] == rows[2]["b"] == "pending" and rows[2]["balance"] == 10


def double_debit(rows):
    return overlapping(rows) and rows[-1]["a"] == rows[-1]["b"] == "paid" and rows[-1]["balance"] == -4


AUDIT = replace(MODEL, scenarios=(
    Scenario("compete", overlapping, (Fault("stale_balance", 5, double_debit),)),
))


def exercise(tla, tmp_path, order, stale):
    from .withdrawals import account

    with account(tmp_path / "bank.sqlite", stale=stale) as driver:
        tla.watch(driver, "execute", driver.snapshot)
        for command in order:
            driver.execute(command)
            assert driver.snapshot()["event"] == command
        end = driver.snapshot()
        if stale and order in OVERLAP:
            assert (end["balance"], end["a"], end["b"]) == (-4, "paid", "paid")
        else:
            winner = "a" if order[-1] == "SettleB" else "b"
            assert end["balance"] == 3 and end[winner] == "paid"
            assert sorted([end["a"], end["b"]]) == ["paid", "refused"]


@pytest.mark.tla(AUDIT, scenario="compete")
@pytest.mark.parametrize("order", OVERLAP, ids="-".join)
def test_competing(tla, tmp_path, order, tla_fault):
    exercise(tla, tmp_path, order, stale=tla_fault == "stale_balance")


@pytest.mark.tla(MODEL)
@pytest.mark.parametrize("order", SERIAL, ids="-".join)
@pytest.mark.parametrize("stale", [False, True])
def test_serial(tla, tmp_path, order, stale):
    exercise(tla, tmp_path, order, stale)

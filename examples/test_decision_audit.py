from pathlib import Path

import pytest

from pytest_tlaplus import Contract, Fault, Scenario


def approved(rows):
    return rows[0]["status"] == "pending" and rows[1]["status"] == "approved"


def lost_decision(rows):
    return approved(rows) and rows[1]["decided"] is False


approval = Contract(
    Path(__file__).with_name("Approval.tla"),
    fields=("status", "decided"),
    invariants=("DecisionRecorded",),
    scenarios=(
        Scenario(
            "approve",
            activated=approved,
            faults=(
                Fault("drop_write", observation=2, evidence=lost_decision),
                Fault("hide_decision", layer="observer", observation=2, evidence=lost_decision),
            ),
        ),
    ),
)


class Request:
    def __init__(self, observer=None):
        self.observer = observer
        self.status = "pending"
        self.decision = None

    def record_decision(self, actor):
        self.decision = actor
        if self.observer:
            self.observer.writer("examples/test_decision_audit.py")

    def approve(self, actor):
        self.record_decision(actor)
        self.status = "approved"


@pytest.fixture
def pending_request(tla, tla_fault, monkeypatch):
    item = Request(tla)
    if tla_fault == "drop_write":
        monkeypatch.setattr(item, "record_decision", lambda actor: None)

    def snapshot():
        decided = item.decision is not None
        if tla_fault == "hide_decision":
            decided = False
        return {"status": item.status, "decided": decided}

    tla.watch(item, "approve", snapshot)
    return item


@pytest.mark.tla(approval, scenario="approve")
def test_approve(pending_request):
    pending_request.approve("alice")
    assert pending_request.status == "approved"

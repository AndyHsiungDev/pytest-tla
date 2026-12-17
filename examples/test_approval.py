from pathlib import Path

import pytest

from pytest_tlaplus import Contract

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
    tla.watch(item, "approve", lambda: {
        "status": item.status,
        "decided": item.decision is not None,
    })
    return item


@pytest.mark.tla(approval)
def test_approve(pending_request):
    pending_request.approve("alice")
    assert pending_request.status == "approved"

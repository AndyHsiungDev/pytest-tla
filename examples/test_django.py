from pathlib import Path

import pytest

from pytest_tlaplus import Contract

pytest.importorskip("django")
from django.db import connection, models, transaction

approval = Contract(
    Path(__file__).with_name("Approval.tla"),
    fields=("status", "decided"),
    invariants=("DecisionRecorded",),
)


@pytest.fixture(scope="module")
def request_model(django_example):

    class ApprovalRequest(models.Model):
        status = models.CharField(max_length=20, default="pending")
        actor = models.CharField(max_length=50, null=True)

        class Meta:
            app_label = "example"

        @transaction.atomic
        def approve(self, actor):
            self.actor = actor
            self.status = "approved"
            self.save()

    with connection.schema_editor() as schema:
        schema.create_model(ApprovalRequest)
    yield ApprovalRequest
    with connection.schema_editor() as schema:
        schema.delete_model(ApprovalRequest)


@pytest.fixture
def pending_request(request_model, tla):
    item = request_model.objects.create()

    def snapshot():
        stored = request_model.objects.get(pk=item.pk)
        return {"status": stored.status, "decided": stored.actor is not None}

    tla.watch(item, "approve", snapshot)
    return item


@pytest.mark.tla(approval)
def test_approve(pending_request):
    pending_request.approve("alice")
    assert pending_request.status == "approved"

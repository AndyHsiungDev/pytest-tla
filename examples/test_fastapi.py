from pathlib import Path

import pytest

from pytest_tlaplus import Contract

fastapi = pytest.importorskip("fastapi")
httpx = pytest.importorskip("httpx")

approval = Contract(
    Path(__file__).with_name("Approval.tla"),
    fields=("status", "decided"),
    invariants=("DecisionRecorded",),
)


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client(tla):
    app = fastapi.FastAPI()
    state = {"status": "pending", "actor": None}

    @app.post("/approve")
    async def approve(actor: str):
        state.update(status="approved", actor=actor)
        return {"status": state["status"]}

    def snapshot():
        return {"status": state["status"], "decided": state["actor"] is not None}

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        tla.watch(client, "post", snapshot)
        yield client


@pytest.mark.anyio
@pytest.mark.tla(approval)
async def test_approve(client):
    response = await client.post("/approve", params={"actor": "alice"})
    assert response.json() == {"status": "approved"}

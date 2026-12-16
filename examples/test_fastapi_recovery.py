import asyncio
import sqlite3
from contextlib import closing, suppress

import pytest

from .recovery import RECOVERED, RECOVERY, recovery_contract

pytest.importorskip("aiosqlite")
pytest.importorskip("fastapi")
httpx = pytest.importorskip("httpx")
from .async_recovery import make_app


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def service(tmp_path, tla):
    database = tmp_path / "fastapi.db"
    with closing(sqlite3.connect(database)) as reader:
        reader.execute("CREATE TABLE approvals (approved INTEGER, decisions INTEGER)")
        reader.execute("INSERT INTO approvals VALUES (0, 0)")
        reader.commit()
        app = make_app(database, reader, tla)
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            assert not app.state.accepted.is_set()
            yield client, app.state
            assert app.state.pending == 0


@pytest.mark.anyio
@pytest.mark.tla(recovery_contract, scenario="recovery")
async def test_recovery(service, tla_fault):
    client, state = service
    request = asyncio.create_task(client.post("/approve?pause=true"))
    try:
        await asyncio.wait_for(state.accepted.wait(), timeout=5)
        assert state.observed == RECOVERED[:2]
    finally:
        request.cancel()
        with suppress(asyncio.CancelledError):
            await request
    assert request.cancelled()
    assert state.observed == RECOVERED[:3]
    for delivery in range(2):
        state.completed.clear()
        response = await client.post("/callback", params={"drop": tla_fault is not None})
        assert response.status_code == 202
        await asyncio.wait_for(state.completed.wait(), timeout=5)
        assert len(state.observed) == 4 + delivery
        assert state.observed[-1]["approved"]
    if tla_fault is None:
        assert state.observed == RECOVERED
    else:
        assert state.observed[3]["writes"] == 0


@pytest.mark.anyio
@pytest.mark.tla(RECOVERY)
async def test_commit(service):
    client, state = service
    response = await client.post("/approve")
    assert response.status_code == 200
    assert state.observed == [*RECOVERED[:2], dict(RECOVERED[3], phase="commit")]

import asyncio

import aiosqlite
from fastapi import BackgroundTasks, FastAPI


def make_app(database, reader, tla):
    app = FastAPI()
    state = app.state
    state.phase = "start"
    state.accepted = asyncio.Event()
    state.completed = asyncio.Event()
    state.observed = []
    state.pending = 0

    def snapshot():
        approved, count = reader.execute("SELECT * FROM approvals").fetchone()
        row = dict(
            phase=state.phase, accepted=state.accepted.is_set(),
            approved=bool(approved), writes=count,
        )
        state.observed.append(row)
        return row

    @app.post("/approve")
    async def approve(pause: bool = False):
        with tla.transaction(snapshot):
            async with aiosqlite.connect(database) as writer:
                await writer.execute("UPDATE approvals SET approved=1, decisions=1")
                state.phase = "accepted"
                state.accepted.set()
                tla.observe(**snapshot())
                try:
                    if pause:
                        await asyncio.Event().wait()
                    await writer.commit()
                    state.phase = "commit"
                except asyncio.CancelledError:
                    await writer.rollback()
                    state.phase = "rollback"
                    raise
        return {"approved": True}

    async def recover(drop):
        state.pending += 1
        try:
            with tla.transaction(snapshot):
                async with aiosqlite.connect(database) as writer:
                    cursor = await writer.execute(
                        "UPDATE approvals SET approved=1, decisions=decisions+? WHERE approved=0",
                        (int(not drop),),
                    )
                    await writer.commit()
                    state.phase = "callback" if cursor.rowcount else "duplicate"
            state.completed.set()
        finally:
            state.pending -= 1

    @app.post("/callback", status_code=202)
    async def callback(tasks: BackgroundTasks, drop: bool = False):
        tasks.add_task(recover, drop)
        return {"accepted": True}

    return app

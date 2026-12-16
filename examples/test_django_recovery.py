import sqlite3
from contextlib import closing

import pytest

from .recovery import RECOVERY, RECOVERED, recovery_contract

pytest.importorskip("django")
from django.db import connections, transaction


@pytest.fixture
def database(tmp_path, django_example):
    name = tmp_path / "recovery.db"
    alias = "recovery_example"
    config = connections.databases
    assert alias not in config
    config[alias] = {**config["default"], "NAME": str(name)}
    writer = connections[alias]
    try:
        with writer.cursor() as cursor:
            cursor.execute("CREATE TABLE approvals (approved INTEGER, decisions INTEGER)")
            cursor.execute("INSERT INTO approvals VALUES (0, 0)")
        with closing(sqlite3.connect(name)) as reader:
            yield alias, reader
    finally:
        writer.close()
        del connections[alias]
        del config[alias]


@pytest.mark.tla(recovery_contract, scenario="recovery")
def test_recovery(database, tla, tla_fault):
    alias, reader = database
    remote = []
    observed = []
    phase = "start"

    def snapshot():
        approved, count = reader.execute("SELECT * FROM approvals").fetchone()
        row = dict(phase=phase, accepted=bool(remote), approved=bool(approved), writes=count)
        observed.append(row)
        return row

    with pytest.raises(ConnectionAbortedError):
        with tla.transaction(snapshot), transaction.atomic(using=alias):
            with connections[alias].cursor() as cursor:
                cursor.execute("UPDATE approvals SET approved=1, decisions=1")
                cursor.execute("SELECT decisions FROM approvals")
                assert cursor.fetchone() == (1,)
            remote.append("accepted")
            phase = "accepted"
            tla.observe(**snapshot())
            phase = "rollback"
            raise ConnectionAbortedError

    for phase in ("callback", "duplicate"):
        with tla.transaction(snapshot), transaction.atomic(using=alias):
            with connections[alias].cursor() as cursor:
                cursor.execute(
                    "UPDATE approvals SET approved=1, decisions=decisions+%s WHERE approved=0",
                    [int(tla_fault is None)],
                )
                assert cursor.rowcount == int(phase == "callback")
    assert observed[-1]["approved"]
    if tla_fault is None:
        assert observed == RECOVERED


@pytest.mark.tla(RECOVERY)
def test_commit(database, tla):
    alias, reader = database
    phase = "start"

    def snapshot():
        approved, count = reader.execute("SELECT * FROM approvals").fetchone()
        return dict(phase=phase, accepted=phase != "start", approved=bool(approved), writes=count)

    with tla.transaction(snapshot), transaction.atomic(using=alias):
        with connections[alias].cursor() as cursor:
            cursor.execute("UPDATE approvals SET approved=1, decisions=1")
        phase = "accepted"
        tla.observe(**snapshot())
        phase = "commit"
    assert snapshot()["writes"] == 1

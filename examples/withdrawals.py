"""Deterministically interleave two clients at the read and debit boundaries."""

import sqlite3
from contextlib import ExitStack, closing, contextmanager


class Account:
    def __init__(self, clients, observer, stale):
        self.clients = clients
        self.observer = observer
        self.stale = stale
        self.quotes = {}

    def execute(self, command):
        client = command[-1]
        connection = self.clients[client]
        with connection:
            if command == "Read" + client:
                self.quotes[client] = connection.execute("SELECT balance FROM account").fetchone()[0]
                connection.execute("INSERT INTO requests VALUES (?, 'pending')", (client,))
            elif command == "Settle" + client:
                # The faulty client authorizes the debit against the old quote.
                available = "?" if self.stale else "balance"
                params = (self.quotes[client],) if self.stale else ()
                debit = connection.execute(
                    f"UPDATE account SET balance = balance - 7 WHERE {available} >= 7", params
                )
                status = "paid" if debit.rowcount else "refused"
                updated = connection.execute(
                    "UPDATE requests SET status = ? WHERE id = ? AND status = 'pending'",
                    (status, client),
                )
                if not updated.rowcount:
                    raise ValueError("No pending request")
            else:
                raise ValueError(command)
            connection.execute("UPDATE account SET event = ?", (command,))

    def snapshot(self):
        balance, event = self.observer.execute("SELECT balance, event FROM account").fetchone()
        requests = dict(self.observer.execute("SELECT id, status FROM requests"))
        return dict(balance=balance, event=event,
                    a=requests.get("A", "new"), b=requests.get("B", "new"))


@contextmanager
def account(path, *, stale=False):
    with ExitStack() as stack:
        def connect():
            return stack.enter_context(closing(sqlite3.connect(path)))

        observer = connect()
        with observer:
            observer.execute("CREATE TABLE account (balance INTEGER, event TEXT)")
            observer.execute("INSERT INTO account VALUES (10, 'start')")
            observer.execute("CREATE TABLE requests (id TEXT PRIMARY KEY, status TEXT)")
        yield Account({"A": connect(), "B": connect()}, observer, stale)

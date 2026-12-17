import json
import subprocess
import time
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory

import z3

from pytest_tlaplus.coverage import explore
from pytest_tlaplus.replay import Case, replay, schedules

from .delivery import DELIVERY, Driver, exposes_duplicate

ACTIONS = ("Callback", "Retry")


def symbolic():
    solver = z3.Solver()
    order = z3.Bools("first second")
    solver.add(order[0] != order[1])
    while (status := solver.check()) == z3.sat:
        model = solver.model()
        yield tuple(ACTIONS[int(z3.is_true(model[event]))] for event in order)
        solver.add(z3.Or(*(event != model[event] for event in order)))
    if status != z3.unsat:
        raise RuntimeError("Incomplete Z3 search")


def apalache():
    with TemporaryDirectory() as folder:
        work = Path(folder)
        module = DELIVERY.module
        (work / module.name).write_bytes(module.read_bytes())
        result = subprocess.run(
            ["apalache-mc", "check", "--inv=NotDone", "--length=2", "--no-deadlock",
             "--view=View", "--max-error=3", module.name],
            cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60,
        )
        if result.returncode != 12 or "Found 2 error(s)" not in result.stdout:
            raise RuntimeError(result.stdout)
        for path in work.rglob("violation[0-9]*.itf.json"):
            states = json.loads(path.read_text())["states"]
            if len(states) != 3 or not all(states[-1][k] for k in ("callbackDone", "retryDone")):
                raise ValueError("Unexpected counterexample")
            yield ACTIONS if states[1]["callbackDone"] else ACTIONS[::-1]


def compare():
    reference = set(permutations(ACTIONS))
    for name, generate in [
        ("enumeration", lambda: permutations(ACTIONS)),
        ("TLC", lambda: schedules(explore(DELIVERY, steps=2))),
        ("Apalache", apalache),
        ("Z3", symbolic),
    ]:
        start = time.perf_counter()
        orders = set()
        for order in generate():
            if not orders:
                first = time.perf_counter() - start
            orders.add(order)
        elapsed = time.perf_counter() - start
        if orders != reference:
            raise RuntimeError(f"{name} produced {orders}")
        failures = []
        for order in sorted(orders):
            case = Case(order, 7)
            replay(DELIVERY, Driver, case)
            if exposes_duplicate(case):
                failures.append((order, 3))
        if failures != [(ACTIONS, 3)]:
            raise RuntimeError(f"Unexpected failures {failures}")
        print(name, f"first={first:.6f}s total={elapsed:.6f}s", sorted(orders), failures)


if __name__ == "__main__":
    compare()

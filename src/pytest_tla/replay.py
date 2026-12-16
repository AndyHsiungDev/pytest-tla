import json
from dataclasses import asdict, dataclass
from pathlib import Path

from .contract import Contract, Scalar
from .coverage import Inventory


class SchedulingError(RuntimeError):
    pass


@dataclass(frozen=True)
class Case:
    actions: tuple[str, ...]
    payload: Scalar

    def __post_init__(self):
        if not self.actions or any(type(a) is not str or not a for a in self.actions):
            raise ValueError("Expected nonempty action names")
        if type(self.payload) not in (str, int, bool):
            raise ValueError("Expected a scalar payload")

    def save(self, path: Path):
        path.write_text(json.dumps(asdict(self), sort_keys=True) + "\n")

    @classmethod
    def load(cls, path: Path):
        data = json.loads(path.read_text())
        if not isinstance(data["actions"], list):
            raise ValueError("Expected a list of actions")
        return cls(tuple(data["actions"]), data["payload"])


def schedules(inventory: Inventory) -> tuple[tuple[str, ...], ...]:
    if not inventory.complete:
        raise SchedulingError("Path limit reached")
    orders = {path.actions for path in inventory.paths}
    if not orders or () in orders:
        raise SchedulingError("No executable step")
    return tuple(sorted(orders))


def replay(contract: Contract, factory, case: Case, *, scenario=None):
    driver = factory()
    rows = [dict(driver.snapshot())]
    for index, action in enumerate(case.actions, start=1):
        if driver.execute(action, case.payload) is not True:
            raise SchedulingError(f"Command {index} ({action}) did not complete")
        rows.append(dict(driver.snapshot()))
    contract.check(rows, scenario=scenario)
    return rows

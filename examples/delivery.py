from pathlib import Path

from pytest_tlaplus import Contract, TraceMismatch
from pytest_tlaplus.replay import replay

DELIVERY = Contract(
    Path(__file__).with_name("Delivery.tla"),
    ("callbackDone", "retryDone", "writes"), ("WriteOnce",),
)


class Driver:
    def __init__(self, *, defect=False):
        self.done = set()
        self.writes = 0
        self.defect = defect

    def snapshot(self):
        return dict(
            callbackDone="Callback" in self.done, retryDone="Retry" in self.done,
            writes=self.writes,
        )

    def execute(self, action, payload):
        if action not in ("Callback", "Retry") or action in self.done:
            return False
        if not self.done or (self.defect and action == "Retry" and payload >= 7):
            self.writes += 1
        self.done.add(action)
        return True


def exposes_duplicate(case, factory=None):
    driver = factory() if factory else Driver(defect=True)
    try:
        replay(DELIVERY, lambda: driver, case)
    except TraceMismatch as exc:
        if exc.observation == 3 and driver.snapshot() == dict(
            callbackDone=True, retryDone=True, writes=2,
        ):
            return True
        raise
    return False

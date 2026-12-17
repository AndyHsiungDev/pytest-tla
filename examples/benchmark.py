"""Compare isolated trace checks with a single finite Delivery graph."""

import json
from contextlib import nullcontext
from dataclasses import asdict
from itertools import product
from statistics import median
from time import perf_counter_ns

from pytest_tlaplus import TraceMismatch
from pytest_tlaplus.coverage import explore
from pytest_tlaplus.plugin import Recorder
from pytest_tlaplus.timing import measure_tlc

from .delivery import DELIVERY

STATES = {
    "S": dict(callbackDone=False, retryDone=False, writes=0),
    "C": dict(callbackDone=True, retryDone=False, writes=1),
    "R": dict(callbackDone=False, retryDone=True, writes=1),
    "B": dict(callbackDone=True, retryDone=True, writes=1),
}
CORPUS = tuple("".join(seq) for n in (2, 3) for seq in product(STATES, repeat=n))


class Player:
    def __init__(self, state):
        self.state = state

    def advance(self, state):
        self.state = state

    def snapshot(self):
        return STATES[self.state]


def _record(names, watched):
    recordings = []
    recorder = Recorder() if watched else None
    for name in names:
        player = Player(name[0])
        with recorder.execution(recordings.append) if recorder else nullcontext():
            if recorder:
                recorder.watch(player, "advance", player.snapshot)
            for state in name[1:]:
                player.advance(state)
    return {name: recording.rows for name, recording in zip(names, recordings)}


def _recording(names):
    # Alternate runs over exactly the same inputs. Include watch setup and undo.
    plain, watched = [], []
    for _ in range(21):
        start = perf_counter_ns()
        _record(names, False)
        plain.append(perf_counter_ns() - start)
        start = perf_counter_ns()
        histories = _record(names, True)
        watched.append(perf_counter_ns() - start)
    if histories != {name: [STATES[s] for s in name] for name in names}:
        raise RuntimeError("Recorder did not preserve the input corpus")
    return histories, dict(observations=sum(map(len, names)), plain_ns=median(plain),
                           watched_ns=median(watched))


def _check(histories, batch):
    verdicts = {}
    with measure_tlc() as runs:
        start = perf_counter_ns()
        check = explore(DELIVERY, steps=2).checkpoints if batch else DELIVERY.check
        for name, rows in histories.items():
            try:
                check(rows)
            except TraceMismatch as exc:
                if exc.observation is None:
                    raise
                verdicts[name] = exc.observation
            else:
                verdicts[name] = None
        elapsed = perf_counter_ns() - start
    return dict(elapsed_ns=elapsed, runs=[asdict(run) for run in runs], verdicts=verdicts)


def compare(names=CORPUS):
    histories, recording = _recording(names)
    isolated = _check(histories, False)
    batch = _check(histories, True)
    if isolated["verdicts"] != batch["verdicts"]:
        raise RuntimeError("Isolated and batched verdicts differ")
    return dict(recording=recording, isolated=isolated, batch=batch)


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))

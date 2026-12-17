from pathlib import Path

from pytest_tlaplus import Contract, Fault, Scenario

MODEL = Path(__file__).with_name("Recovery.tla")
FIELDS = ("phase", "accepted", "approved", "writes")
RECOVERY = Contract(MODEL, FIELDS, invariants=("DecisionRecorded",))
RECOVERED = [
    dict(phase="start", accepted=False, approved=False, writes=0),
    dict(phase="accepted", accepted=True, approved=False, writes=0),
    dict(phase="rollback", accepted=True, approved=False, writes=0),
    dict(phase="callback", accepted=True, approved=True, writes=1),
    dict(phase="duplicate", accepted=True, approved=True, writes=1),
]


def missing_decision(rows):
    return rows[3]["phase"] == "callback" and rows[3]["approved"] and rows[3]["writes"] == 0


recovery_contract = Contract(
    MODEL,
    FIELDS,
    invariants=("DecisionRecorded",),
    scenarios=(Scenario(
        "recovery",
        activated=lambda rows: rows == RECOVERED,
        faults=(Fault("drop_write", 4, missing_decision),),
    ),),
)

import subprocess

import pytest

from examples.test_decision_audit import Request, approval
from pytest_tlaplus import ObligationError, ToolError
from pytest_tlaplus.mutations import audit_mutations


def run(fault):
    request = Request()
    before = {"status": request.status, "decided": False}
    if fault == "drop_write":
        request.record_decision = lambda actor: None
    request.approve("alice")
    assert request.status == "approved"
    recorded = request.decision is not None and fault != "hide_decision"
    return [before, {"status": request.status, "decided": recorded}]


@pytest.fixture
def mutant(tmp_path):
    module = tmp_path / "Approval.tla"
    module.write_text(approval.module.read_text().replace("decided' = TRUE", "decided' = FALSE"))
    return module


def audit(module, driver=run):
    return audit_mutations(approval, "approve", "DecisionRecorded", module, driver)


def test_three_layers(mutant):
    results = audit(mutant)
    assert [(r["layer"], r["status"], r.get("observation")) for r in results] == [
        ("control", "passed", None), ("model", "killed", None),
        ("implementation", "killed", 2), ("observer", "killed", 2),
    ]
    assert all(r["invariant"] == "DecisionRecorded" for r in results)


def test_survivors():
    assert [r["status"] for r in audit(approval.module, lambda _: run(None))] == [
        "passed", "survived", "survived", "survived"
    ]


def test_bad_evidence(mutant):
    with pytest.raises(ValueError, match="fields"):
        audit(mutant, lambda f: run(None) if f is None else [{}, {}])
    with pytest.raises(ObligationError, match="No evidence"):
        audit(mutant, lambda f: run(None) if f is None else [run(None)[0]] * 2)
    mutant.write_text("invalid")
    with pytest.raises(ToolError):
        audit(mutant)


@pytest.mark.parametrize("extra", ["", "Error: TLC failed to compute successor states.\n"])
def test_incomplete_mutant_result(monkeypatch, mutant, extra):
    invoke = subprocess.run

    def broken(command, **kwargs):
        if f"-DTLA-Library={mutant.parent}" in command:
            output = "Error: Invariant DecisionRecorded is violated.\n" + extra
            return subprocess.CompletedProcess([], 12, stdout=output)
        return invoke(command, **kwargs)

    monkeypatch.setattr(subprocess, "run", broken)
    with pytest.raises(ToolError):
        audit(mutant)

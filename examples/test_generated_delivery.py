"""Generate the order and payload anew for each delivery attempt."""

import pytest

from .delivery import DELIVERY, Driver

pytest.importorskip("hypothesis")
from hypothesis import HealthCheck, given, settings, strategies as st


@pytest.mark.tla(DELIVERY)
@settings(max_examples=5, deadline=None, derandomize=True,
          suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(order=st.permutations(("Callback", "Retry")), payload=st.integers(0, 12))
def test_generated_delivery(tla, order, payload):
    driver = Driver()
    tla.watch(driver, "execute", driver.snapshot)
    for action in order:
        assert driver.execute(action, payload)
    assert driver.writes == 1

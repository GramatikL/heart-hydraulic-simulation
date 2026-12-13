"""Checks that the revised model reproduces the 2022 calculation report.

The report rounded intermediate values (e.g. Q = 0.0916 L/s), so results
are compared with a 1 % tolerance.

    pytest
"""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import heart_model as hm  # noqa: E402

P = hm.Parameters()
approx = lambda v: pytest.approx(v, rel=0.01)  # noqa: E731


def test_flow_quantities_match_report():
    assert hm.area(P) == approx(26.421e-6)
    assert hm.flow_rate(P) == approx(9.16e-5)
    assert hm.velocity(P) == approx(3.467)
    assert hm.viscosity(P) == approx(0.6932e-3)
    assert hm.reynolds(P) == approx(2.90e4)


def test_pipe_losses_match_report():
    # Round trip losses from the report, in kPa
    assert 2 * hm.pipe_loss_kpa(P, 0.035) == approx(7.222)
    assert 2 * hm.pipe_loss_kpa(P, 0.40) == approx(82.662)
    assert 2 * hm.pipe_loss_kpa(P, 0.20) == approx(41.442)


def test_fitting_losses_match_report():
    assert hm.fitting_loss_kpa(P, 6) == approx(36.06)
    assert hm.fitting_loss_kpa(P, 2) == approx(12.02)


def test_body_loss_and_scale_match_report():
    assert hm.section_losses(P)["body"] == approx(184.204)
    table = dict((mmhg, kpa) for mmhg, _, kpa in hm.adapted_pressures(P))
    assert table[120] == approx(192.213)
    assert table[25] == approx(40.044)
    assert table[5] == approx(8.009)


def test_submitted_equations_are_reproduced():
    pressures = {"v4": 192.213, "v1": 8.009, "v2": 40.044, "v3": 8.009}
    h = hm.pump_heads_as_submitted(P, pressures)
    assert h["body"] == approx(184.185)
    assert h["right_ventricle"] == approx(48.083)
    assert h["lungs"] == approx(43.278)
    assert h["left_ventricle"] == approx(48.098)


@pytest.mark.parametrize("f", [0.1, 0.05, 0.0242])
def test_loop_closes(f):
    p = hm.Parameters(friction_factor=f)
    h = hm.pump_heads(p)
    total_loss = sum(hm.section_losses(p).values())
    assert h["right_ventricle"] + h["left_ventricle"] == pytest.approx(total_loss)
    assert h["body_balance"] == pytest.approx(0, abs=1e-9)
    assert h["left_ventricle"] > h["right_ventricle"]


def test_profile_starts_and_ends_at_aorta():
    x, y, _ = hm.pressure_profile(P)
    assert y[0] == pytest.approx(y[-1])
    assert x[0] == 0 and x[-1] == 4
    assert np.all(np.diff(x) > 0)

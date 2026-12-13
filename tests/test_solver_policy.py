from __future__ import annotations

import pytest

from hawa.plugin import Session
from hawa.solver_policy import fluid_preset, resolve_solver_defaults


def test_fluid_preset_air_water_and_errors() -> None:
    air = fluid_preset("Air")
    assert air["name"] == "air"
    assert air["density_kg_m3"] == pytest.approx(1.225)
    assert air["viscosity_m2_s"] == pytest.approx(1.5e-5)

    water = fluid_preset("  water ")
    assert water["name"] == "water"
    assert water["density_kg_m3"] == pytest.approx(998.0)
    assert water["viscosity_m2_s"] == pytest.approx(1.0e-6)

    for bad in ("helium", "", 123, None):
        with pytest.raises(ValueError, match="Fluid preset must be air or water"):
            fluid_preset(bad)


def test_resolve_solver_defaults_auto_manual_and_live_session() -> None:
    low_re = resolve_solver_defaults(dx=0.1, speed=0.5, viscosity=0.01, has_solid=False, requested_collision="auto")
    assert low_re["collision"] == "regularized"
    assert low_re["auto_selected"] is True
    assert low_re["curved_walls_recommended"] is False
    assert low_re["mach"] == pytest.approx(0.05)
    assert low_re["re_cell"] == pytest.approx(5.0)

    high_re = resolve_solver_defaults(dx=0.1, speed=10.0, viscosity=1.5e-5, has_solid=True, requested_collision="AUTO", mach=0.04)
    assert high_re["collision"] == "smagorinsky-v1"
    assert high_re["auto_selected"] is True
    assert high_re["curved_walls_recommended"] is True
    assert high_re["mach"] == pytest.approx(0.04)

    manual = resolve_solver_defaults(dx=0.1, speed=1.0, viscosity=0.01, has_solid=False, requested_collision="trt")
    assert manual["collision"] == "trt"
    assert manual["auto_selected"] is False
    assert "Manual override" in manual["reason"]

    # Both auto-selected collision models must construct and step cleanly in live Session
    for res, speed, nu in ((low_re, 0.5, 0.01), (high_re, 10.0, 1.5e-5)):
        spec = {
            "shape": [8, 6, 6],
            "dx": 0.1,
            "origin_world_m": [0.0, 0.0, 0.0],
            "speed": speed,
            "viscosity": nu,
            "density": 1.225,
            "mach": res["mach"],
            "collision": res["collision"],
            "boundaries": ["inlet", "outlet", "periodic", "periodic", "wall", "slip"],
        }
        sess = Session(spec, "cpu")
        try:
            sess.advance(2)
            assert sess.flow.i == 2
        finally:
            sess.release()

    # Validation errors
    with pytest.raises(ValueError, match="positive finite"):
        resolve_solver_defaults(dx=0.0, speed=1.0, viscosity=1e-5)
    with pytest.raises(ValueError, match="positive finite"):
        resolve_solver_defaults(dx=True, speed=1.0, viscosity=1e-5)
    with pytest.raises(ValueError, match="mach must be in"):
        resolve_solver_defaults(dx=0.1, speed=1.0, viscosity=1e-5, mach=0.3)
    with pytest.raises(ValueError, match="mach must be in"):
        resolve_solver_defaults(dx=0.1, speed=1.0, viscosity=1e-5, mach=True)
    with pytest.raises(ValueError, match="has_solid must be a bool"):
        resolve_solver_defaults(dx=0.1, speed=1.0, viscosity=1e-5, has_solid=1)
    with pytest.raises(ValueError, match="Unsupported collision model"):
        resolve_solver_defaults(dx=0.1, speed=1.0, viscosity=1e-5, requested_collision=42)
    with pytest.raises(ValueError, match="Unsupported collision model"):
        resolve_solver_defaults(dx=0.1, speed=1.0, viscosity=1e-5, requested_collision="bogus")

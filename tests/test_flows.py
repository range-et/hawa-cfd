from __future__ import annotations

import pathlib

import numpy as np
import pytest
import torch

from hawa import flows


def _unit_cube_obj(path: pathlib.Path) -> str:
    path.write_text(
        "v 1.5 1.5 1.5\nv 3.5 1.5 1.5\nv 3.5 3.5 1.5\nv 1.5 3.5 1.5\n"
        "v 1.5 1.5 3.5\nv 3.5 1.5 3.5\nv 3.5 3.5 3.5\nv 1.5 3.5 3.5\n"
        "f 1 4 3\nf 1 3 2\nf 5 6 7\nf 5 7 8\n"
        "f 1 2 6\nf 1 6 5\nf 3 4 8\nf 3 8 7\n"
        "f 1 5 8\nf 1 8 4\nf 2 3 7\nf 2 7 6\n",
        encoding="utf-8",
    )
    return str(path)


def _sample_physical_case() -> dict:
    return {
        "schema": "hawa-physical-case-1",
        "name": "duct",
        "domain": {"origin_m": [0.0, 0.0, 0.0], "size_m": [2.0, 0.4, 0.8], "dx_m": 0.1},
        "fluid": {"density_kg_m3": 1.225, "viscosity_m2_s": 0.05, "speed_m_s": 1.0},
        "boundaries": ["inlet", "outlet", "periodic", "periodic", "wall", "wall"],
    }


def _sample_polar_file(path: pathlib.Path) -> str:
    path.write_text(
        "alpha,cl,cd,cm\n-2.0,-0.22,0.011,-0.01\n0.0,0.0,0.010,0.0\n4.0,0.44,0.012,-0.01\n",
        encoding="utf-8",
    )
    return str(path)


def test_physical_case_and_roughness_flows() -> None:
    case = _sample_physical_case()
    lbm = flows.physical_to_lbm(case, "lbm-mrt", 0.05)
    assert lbm["collision"] == "mrt-v1" and lbm["shape"] == [21, 5, 9]

    of = flows.physical_to_openfoam(case)
    assert of["schema"] == "hawa-openfoam-handoff-1"

    budget = flows.physical_to_lbm_and_budget(case, "lbm-mrt", 0.05)
    assert budget["valid"] is True and budget["estimated_peak_mb"] > 0.0


def test_mesh_and_sgs_flows(tmp_path: pathlib.Path) -> None:
    obj_path = _unit_cube_obj(tmp_path / "cube.obj")
    domain = {"shape": [10, 10, 10], "dx": 0.5, "origin_world_m": [0.0, 0.0, 0.0]}

    solid = flows.mesh_to_solid(obj_path, domain)
    assert len(solid) > 0 and 333 in solid

    links = flows.mesh_to_wall_links(obj_path, domain)
    assert len(links) > 0

    mask = np.zeros((6, 6, 6), dtype=bool)
    mask[:, :, 0] = True
    vd = flows.sgs_wall_damping_factor(mask, 0.1, np.full((6, 6, 6), 0.1), 0.01, 26.0)
    assert vd.shape == (6, 6, 6) and float(vd[2, 2, 0]) == pytest.approx(0.0) and float(vd[2, 2, 5]) > 0.0

    dist = flows.case_solid_wall_distance({"shape": [6, 6, 6], "solid": [0]}, 0.1)
    assert dist.shape == (6, 6, 6) and float(dist[0, 0, 0]) == pytest.approx(0.0)


def test_validation_and_atmosphere_flows() -> None:
    hit_gate = flows.aij_hit_rate_gate([1.0, 2.0, 3.0], [1.0, 2.0, 3.0], 0.05, 0.25, {"hit_rate": {"min": 0.66}})
    assert hit_gate["passed"] is True
    hit_fail = flows.aij_hit_rate_gate([10.0, 20.0, 30.0], [1.0, 2.0, 3.0], 0.05, 0.25, {"hit_rate": {"min": 0.66}})
    assert hit_fail["passed"] is False and "hit_rate" in hit_fail["failures"]
    with pytest.raises(ValueError):
        flows.aij_hit_rate_gate([1.0, 2.0], [1.0, 2.0], 0.05, 0.25, {})

    stat_gate = flows.stationarity_gate([1.0] * 10, 0.5, {"relative_drift": {"max": 0.05}})
    assert stat_gate["passed"] is True
    stat_fail = flows.stationarity_gate([1.0, 1.0, 1.0, 1.0, 2.0, 2.0, 2.0, 2.0], 1.0, {"relative_drift": {"max": 0.05}})
    assert stat_fail["passed"] is False and "relative_drift" in stat_fail["failures"]
    with pytest.raises(ValueError):
        flows.stationarity_gate([1.0] * 10, 0.5, {})

    t = np.linspace(0.0, 10.0, 200)
    drag = np.full_like(t, 0.6)
    lift = 0.2 * np.sin(2.0 * np.pi * 0.5 * t)
    cyl_gate = flows.cylinder_validation_gate(t, drag, lift, 1.0, 1.0, 1.0, 1.0, {"cd_mean": {"min": 1.0, "max": 1.4}})
    assert cyl_gate["passed"] is True
    cyl_fail = flows.cylinder_validation_gate(t, drag, lift, 1.0, 1.0, 1.0, 1.0, {"cd_mean": {"max": 0.5}})
    assert cyl_fail["passed"] is False and "cd_mean" in cyl_fail["failures"]
    with pytest.raises(ValueError):
        flows.cylinder_validation_gate(t, drag, lift, 1.0, 1.0, 1.0, 1.0, {})

    coarse = np.ones((4, 4, 4), dtype=np.float64)
    fine = np.ones((4, 4, 4), dtype=np.float64)
    mass_gate = flows.refinement_mass_gate(coarse, fine, [1, 1, 1], [3, 3, 3], 2, {"relative_error": {"max": 1e-6}})
    assert mass_gate["passed"] is True
    mass_fail = flows.refinement_mass_gate(coarse, fine * 2.0, [1, 1, 1], [3, 3, 3], 2, {"relative_error": {"max": 0.05}})
    assert mass_fail["passed"] is False and "relative_error" in mass_fail["failures"]
    with pytest.raises(ValueError):
        flows.refinement_mass_gate(coarse, fine, [1, 1, 1], [3, 3, 3], 2, {})

    f = torch.ones((19, 6, 6, 6), dtype=torch.float32)
    feq = torch.zeros((19, 6, 6, 6), dtype=torch.float32)
    relaxed = flows.sponge_damping_step(f, feq, (6, 6, 6), 2, 0.2, ["x+"])
    assert relaxed.shape == f.shape and float(relaxed[0, -1, 2, 2]) < 1.0

    traction = flows.neutral_profile_wall_traction(2.0, [5.0, 0.0, 0.0], 10.0, 0.05, 1.225, (0.0, 0.0, 1.0), 0.41)
    assert "traction_on_fluid_pa" in traction and traction["friction_velocity_m_s"] > 0.0


def test_airfoil_openfoam_and_boundary_flows(tmp_path: pathlib.Path) -> None:
    polar_path = _sample_polar_file(tmp_path / "polar.csv")
    op = flows.polar_operating_point(polar_path, None, None, 2.0)
    assert op["cl"] == pytest.approx(0.22)

    wing = flows.polar_wing_analysis(polar_path, None, None, 2.0, 0.3, 0.2, 2.0, 0.0, 0.0, 11)
    assert wing["CL"] > 0.0

    p = lambda face, kind: {"id": face, "face": face, "condition": {"type": kind}}
    spec = {
        "shape": [4, 4, 4],
        "dx": 0.5,
        "speed": 1.0,
        "viscosity": 0.05,
        "boundary_set": {
            "schema": 1,
            "patches": [
                p("x-", "wall"),
                p("x+", "wall"),
                p("y-", "wall"),
                p("y+", "wall"),
                p("z-", "periodic"),
                p("z+", "periodic"),
            ],
        },
    }
    written = flows.openfoam_spec_to_case_dir(
        "c1",
        "desc",
        spec,
        [{"id": "p0", "location_m": [0.5, 0.5, 0.5]}],
        [],
        {"cells": [3, 3, 1], "p_ref_cell": 0},
        2,
        (0.0, 0.0, 0.0),
        {},
        tmp_path / "of_case",
        True,
    )
    assert (pathlib.Path(written["openfoam_dir"]) / "system" / "blockMeshDict").is_file()

    # Neutral external flows: roughness_to_grid, boundary_series_active_layout, neutral_validate_and_compile_links
    from hawa.boundary_contracts import FACES
    from hawa.neutral_external import METHOD
    from test_neutral import case as neutral_case

    ext = neutral_case()
    ext["neutral_precursor"]["mode"] = "external"
    cs = [
        {"type": "velocity", "velocity": [5.0, 0.0, 0.0], "profile": "neutral"},
        {"type": "open", "velocity": [-5.0, 0.0, 0.0], "profile": "neutral"},
        {"type": "periodic"},
        {"type": "periodic"},
        {"type": "wall"},
        {"type": "slip"},
    ]
    ext.update(
        boundary_method=METHOD,
        boundary_set={"schema": 1, "patches": [{"id": f, "face": f, "condition": c} for f, c in zip(FACES, cs)]},
    )
    layout = flows.boundary_series_active_layout(ext)
    assert isinstance(layout, tuple)


def test_namedtuple_multi_output_flows(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    case = _sample_physical_case()
    checked = flows.physical_to_lbm_checked(case, "lbm-mrt", 0.05)
    spec_out, budget_out = checked
    assert checked.spec == spec_out and checked.budget == budget_out
    assert checked.spec["collision"] == "mrt-v1" and checked.budget["valid"] is True
    with pytest.raises(ValueError):
        flows.physical_to_lbm_checked({"schema": "bad"}, "lbm-mrt", 0.05)

    obj_path = _unit_cube_obj(tmp_path / "cube_multi.obj")
    domain = {"shape": [10, 10, 10], "dx": 0.5, "origin_world_m": [0.0, 0.0, 0.0]}
    vox_calls = {"count": 0}
    orig_vox = flows.voxelize_mesh

    def counted_vox(geometry, domain):
        vox_calls["count"] += 1
        return orig_vox(geometry=geometry, domain=domain)

    import hawa.mesh_links as mesh_links_mod
    monkeypatch.setattr(flows, "voxelize_mesh", counted_vox)
    monkeypatch.setattr(mesh_links_mod, "voxelize_mesh", counted_vox)
    mesh_out = flows.mesh_to_solid_and_links(obj_path, domain)
    assert vox_calls["count"] == 1
    solid_out, links_out = mesh_out
    assert mesh_out.solid == solid_out and mesh_out.wall_links == links_out
    assert len(mesh_out.solid) > 0 and len(mesh_out.wall_links) > 0

    spec = {"shape": [6, 6, 6], "dx": 0.5, "speed": 1.0, "viscosity": 0.1, "collision": "mrt-v1"}
    v06_out = flows.v06_session_and_slice(spec, "cpu", {"axis": 2, "index": 3, "field": "speed"})
    try:
        sess, sl = v06_out
        assert v06_out.session is sess and v06_out.slice_data is sl
        assert sl["field"] == "speed" and len(sl["vectors"]) == len(sl["values"])
    finally:
        v06_out.session.release()

    # Slicing failure after successful session creation must release the session before re-raising.
    created_sessions = []
    orig_make = flows.make_v06_session

    def tracked_make(spec, device):
        s = orig_make(spec=spec, device=device)
        created_sessions.append(s)
        return s

    monkeypatch.setattr(flows, "make_v06_session", tracked_make)
    with pytest.raises(ValueError, match="Slice index outside domain"):
        flows.v06_session_and_slice(spec, "cpu", {"axis": 2, "index": 999, "field": "speed"})
    assert len(created_sessions) == 1
    assert created_sessions[0].flow is None and created_sessions[0].solver is None

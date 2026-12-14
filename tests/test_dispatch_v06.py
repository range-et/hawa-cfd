from __future__ import annotations

import json

import pytest

from hawa.dispatch_v06 import dispatch_v06, dispatch_v06_json, make_v06_session, slice_with_vectors
from hawa.physical_case import adapt_case_to_lbm


def _sample_spec(collision: str) -> dict:
    return {
        "shape": [8, 6, 6],
        "dx": 0.1,
        "origin_world_m": [0.0, 0.0, 0.0],
        "speed": 1.0,
        "viscosity": 0.01,
        "density": 1.225,
        "mach": 0.05,
        "collision": collision,
        "boundaries": ["inlet", "outlet", "periodic", "periodic", "wall", "slip"],
    }


def test_make_v06_session_runs_standard_mrt_and_vandriest_live() -> None:
    for coll in ("regularized", "mrt-v1", "vandriest-v1"):
        sess = make_v06_session(_sample_spec(coll), "cpu")
        try:
            sess.advance(2)
            assert sess.flow.i == 2
            sl = slice_with_vectors(sess, {"axis": 2, "index": 2, "field": "speed"})
            assert "vectors" in sl
            assert len(sl["vectors"]) == len(sl["values"])
            assert len(sl["vectors"][0]) == 3
            assert any(abs(v[0]) > 0.0 for v in sl["vectors"])
        finally:
            sess.release()


def test_dispatch_v06_and_json_wrapper() -> None:
    sess = make_v06_session(_sample_spec("mrt-v1"), "cpu")
    try:
        sess.advance(2)
        res = dispatch_v06({"op": "slice_v06", "session_obj": sess, "axis": 2, "index": 2, "field": "speed"})
        assert "vectors" in res and len(res["vectors"]) == len(res["values"])
    finally:
        sess.release()

    # Delegates standard ops cleanly
    check_res = dispatch_v06({"op": "check", "case": _sample_spec("regularized")})
    assert isinstance(check_res, dict)

    # JSON wrapper success + error
    ok_payload = json.loads(dispatch_v06_json(json.dumps({"op": "check", "case": _sample_spec("regularized")})))
    assert ok_payload["ok"] is True

    err_payload = json.loads(dispatch_v06_json(json.dumps({"op": "slice_v06"})))
    assert err_payload["ok"] is False and "session_obj" in err_payload["error"]

    with pytest.raises(ValueError, match="Request must be a dict"):
        dispatch_v06("not-a-dict")  # type: ignore[arg-type]


def test_adapt_case_to_lbm_mrt_and_vandriest_compose_with_v06_session() -> None:
    case = {
        "schema": "hawa-physical-case-1",
        "domain": {"origin_m": [0.0, 0.0, 0.0], "size_m": [0.7, 0.5, 0.5], "dx_m": 0.1},
        "fluid": {"density_kg_m3": 1.225, "viscosity_m2_s": 0.01, "speed_m_s": 1.0},
        "boundaries": ["inlet", "outlet", "periodic", "periodic", "wall", "slip"],
        "probes_m": [[0.3, 0.2, 0.2]],
        "physics_flags": {},
    }
    lbm_keys = ("shape", "dx", "origin_world_m", "speed", "viscosity", "density", "mach", "collision", "boundaries")
    for method, expected in (("lbm-mrt", "mrt-v1"), ("lbm-vandriest", "vandriest-v1")):
        adapted = adapt_case_to_lbm(case, method=method, mach=0.05)
        assert adapted["collision"] == expected
        sess = make_v06_session({k: adapted[k] for k in lbm_keys}, "cpu")
        try:
            sess.advance(2)
            assert sess.flow.i == 2
        finally:
            sess.release()

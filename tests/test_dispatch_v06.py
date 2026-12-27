from __future__ import annotations

import json
import types

import numpy as np
import pytest

from hawa.dispatch_v06 import (
    _wall_mask,
    dispatch_v06,
    dispatch_v06_json,
    make_v06_session,
    slice_with_vectors,
)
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


def test_make_v06_session_distinct_case_hashes_and_detached_spec() -> None:
    keys = {}
    for coll in ("regularized", "mrt-v1", "vandriest-v1"):
        spec = _sample_spec(coll)
        sess = make_v06_session(spec, "cpu")
        try:
            spec["boundaries"][0] = "mutated"
            assert sess.spec["boundaries"][0] == "inlet"
            keys[coll] = sess.key
            assert sess.status()["case_hash"] == sess.key
            sess.advance(2)
            assert sess.flow.i == 2
        finally:
            sess.release()
    assert len(set(keys.values())) == 3


def test_vandriest_includes_domain_walls_and_rejects_moving_bodies() -> None:
    sess = make_v06_session(_sample_spec("vandriest-v1"), "cpu")
    try:
        dist = sess.solver.collision.wall_distance_np
        assert dist is not None
        assert np.isfinite(dist).all()
        # z=0 is a wall face ("wall" at boundaries[4]), z=5 is slip
        assert dist[3, 3, 0] == pytest.approx(0.0)
        assert dist[3, 3, 1] < dist[3, 3, 4]
    finally:
        sess.release()

    # Fallback when flow.solid is None and boundary_set marks z- as wall
    fake_session = types.SimpleNamespace(flow=types.SimpleNamespace(solid=None, resolution=(4, 4, 4)))
    bset_spec = {
        "speed": 1.0,
        "boundary_set": {
            "schema": 1,
            "patches": [
                {"id": "x0", "face": "x-", "condition": {"type": "velocity", "velocity": [1.0, 0.0, 0.0]}},
                {"id": "x1", "face": "x+", "condition": {"type": "open"}},
                {"id": "y0", "face": "y-", "condition": {"type": "periodic"}},
                {"id": "y1", "face": "y+", "condition": {"type": "periodic"}},
                {"id": "z0", "face": "z-", "condition": {"type": "wall"}},
                {"id": "z1", "face": "z+", "condition": {"type": "slip"}},
            ],
        },
    }
    mask_bset = _wall_mask(fake_session, bset_spec)  # type: ignore[arg-type]
    assert mask_bset.shape == (4, 4, 4) and mask_bset[:, :, 0].all() and not mask_bset[:, :, 1:].any()

    moving_spec = _sample_spec("vandriest-v1")
    moving_spec["moving_bodies"] = [{"id": "b1"}]
    with pytest.raises(ValueError, match="moving_bodies"):
        make_v06_session(moving_spec, "cpu")


def test_slice_with_vectors_uses_single_snapshot_and_validates_inputs() -> None:
    sess = make_v06_session(_sample_spec("mrt-v1"), "cpu")
    try:
        sess.advance(2)
        calls = 0
        orig_fields = sess.fields

        def counting_fields(*args, **kwargs):
            nonlocal calls
            calls += 1
            return orig_fields(*args, **kwargs)

        sess.fields = counting_fields  # type: ignore[method-assign]
        sl = slice_with_vectors(sess, {"axis": 2, "index": 2, "field": "speed"})
        assert calls == 1
        assert "vectors" in sl
        assert len(sl["vectors"]) == len(sl["values"])
        assert len(sl["vectors"][0]) == 3
        assert any(abs(v[0]) > 0.0 for v in sl["vectors"])

        with pytest.raises(ValueError, match="Slice axis"):
            slice_with_vectors(sess, {"axis": 5, "index": 0})
        with pytest.raises(ValueError, match="Slice index"):
            slice_with_vectors(sess, {"axis": 2, "index": 99})
        with pytest.raises(ValueError, match="Slice field"):
            slice_with_vectors(sess, {"axis": 2, "index": 2, "field": "bogus"})
    finally:
        sess.release()

    # 2D slice path
    sess2d = make_v06_session({"example": "tgv2d-bgk", "size": 8}, "cpu")
    try:
        sl2d = slice_with_vectors(sess2d, {"field": "speed"})
        assert sl2d["shape"] == [8, 8]
        assert len(sl2d["vectors"]) == 64
        assert len(sl2d["vectors"][0]) == 3
    finally:
        sess2d.release()


def test_dispatch_v06_json_end_to_end_and_error_paths() -> None:
    # End-to-end JSON create (mrt-v1) -> step -> slice_v06 by session ID -> close
    created = json.loads(
        dispatch_v06_json(json.dumps({"op": "create", "case": _sample_spec("mrt-v1"), "device": "cpu"}))
    )
    assert created["ok"] is True
    sid = created["result"]["session"]
    try:
        stepped = json.loads(dispatch_v06_json(json.dumps({"op": "step", "session": sid, "steps": 2})))
        assert stepped["ok"] is True and stepped["result"]["steps"] == 2

        sliced = json.loads(
            dispatch_v06_json(json.dumps({"op": "slice_v06", "session": sid, "axis": 2, "index": 2, "field": "speed"}))
        )
        assert sliced["ok"] is True
        assert len(sliced["result"]["vectors"]) == len(sliced["result"]["values"])
        assert any(abs(v[0]) > 0.0 for v in sliced["result"]["vectors"])
    finally:
        closed = json.loads(dispatch_v06_json(json.dumps({"op": "close", "session": sid})))
        assert closed["ok"] is True

    # Direct session_obj path and create_v06
    sess = make_v06_session(_sample_spec("mrt-v1"), "cpu")
    try:
        res = dispatch_v06({"op": "slice_v06", "session_obj": sess, "axis": 2, "index": 2, "field": "speed"})
        assert len(res["vectors"]) == len(res["values"])
    finally:
        sess.release()

    # Standard delegation
    ok_check = json.loads(dispatch_v06_json(json.dumps({"op": "check", "case": _sample_spec("regularized")})))
    assert ok_check["ok"] is True

    # Error paths
    err_missing = json.loads(dispatch_v06_json(json.dumps({"op": "slice_v06"})))
    assert err_missing["ok"] is False and "session" in err_missing["error"]

    err_bad_obj = json.loads(dispatch_v06_json(json.dumps({"op": "slice_v06", "session_obj": "not-a-session"})))
    assert err_bad_obj["ok"] is False and "session_obj" in err_bad_obj["error"]

    err_unknown = json.loads(dispatch_v06_json(json.dumps({"op": "slice_v06", "session": "missing-id"})))
    assert err_unknown["ok"] is False and "Unknown session" in err_unknown["error"]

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


def test_slice_session_or_release_cleans_up_on_error() -> None:
    from hawa.dispatch_v06 import slice_session_or_release

    ok_sess = make_v06_session(_sample_spec("mrt-v1"), "cpu")
    try:
        sl = slice_session_or_release(ok_sess, {"axis": 2, "index": 2, "field": "speed"})
        assert sl["field"] == "speed" and ok_sess.flow is not None
    finally:
        ok_sess.release()

    bad_sess = make_v06_session(_sample_spec("mrt-v1"), "cpu")
    with pytest.raises(ValueError, match="Slice index outside domain"):
        slice_session_or_release(bad_sess, {"axis": 2, "index": 999, "field": "speed"})
    assert bad_sess.flow is None and bad_sess.solver is None

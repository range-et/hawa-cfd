from __future__ import annotations

import json
from typing import Any, Dict

from hawa.mrt_collision import MRTCollisionV1
from hawa.plugin import Session, _dispatch_slice, dispatch, sample_arrays
from hawa.sgs_damped import VanDriestSmagorinskyV1

EXTENDED_COLLISIONS = ("mrt-v1", "vandriest-v1")


def make_v06_session(spec: Dict[str, Any], device: str = "cpu") -> Session:
    """Create a live Hawa Session supporting standard, mrt-v1, and vandriest-v1 collisions."""
    collision_name = spec.get("collision", "regularized")
    if collision_name not in EXTENDED_COLLISIONS:
        return Session(spec, device)

    proxy_spec = dict(spec)
    proxy_spec["collision"] = "regularized"
    session = Session(proxy_spec, device)
    tau = session.flow.units.relaxation_parameter_lu

    if collision_name == "mrt-v1":
        session.solver.collision = MRTCollisionV1(tau)
    else:
        solid_np = session.flow.solid.detach().cpu().numpy() if getattr(session.flow, "solid", None) is not None else None
        session.solver.collision = VanDriestSmagorinskyV1(
            tau,
            dx=float(spec["dx"]),
            viscosity=float(spec["viscosity"]),
            solid=solid_np,
        )
    session.spec = dict(spec)
    return session


def slice_with_vectors(session: Session, request: Dict[str, Any]) -> Dict[str, Any]:
    """Sample a slice and attach true 3D velocity vectors for viewport arrow rendering."""
    result = _dispatch_slice(session, request)
    fields = session.fields(bool(request.get("mean", False)))
    ndim = len(fields["density"].shape)
    coords = [tuple(int(c) for c in p[:ndim]) for p in result["coordinates"]]
    sampled = sample_arrays(fields, coords)
    result["vectors"] = [
        list(p["velocity"]) + [0.0] * (3 - len(p["velocity"])) if p else [0.0, 0.0, 0.0]
        for p in sampled
    ]
    return result


def dispatch_v06(request: Dict[str, Any]) -> Dict[str, Any]:
    """Dispatch a Hawa request with v0.6 slice vector enrichment while preserving pinned plugin.py."""
    if not isinstance(request, dict) or "op" not in request:
        raise ValueError("Request must be a dict containing 'op'")
    if request["op"] == "slice_v06":
        session = request.get("session_obj")
        if not isinstance(session, Session):
            raise ValueError("slice_v06 requires a live Session in 'session_obj'")
        return slice_with_vectors(session, request)
    return dispatch(request)


def dispatch_v06_json(payload: str) -> str:
    """JSON wrapper for dispatch_v06."""
    try:
        data = json.loads(payload)
        return json.dumps({"ok": True, "result": dispatch_v06(data)})
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)})

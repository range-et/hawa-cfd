from __future__ import annotations

import json
from typing import Any, Dict

import numpy as np

from hawa.boundary_contracts import conditions
from hawa.mrt_collision import MRTCollisionV1
from hawa.plugin import REGISTRY_LOCK, SESSIONS, Session, canonical, case_key, dispatch, sample_arrays
from hawa.sgs_damped import VanDriestSmagorinskyV1

EXTENDED_COLLISIONS = ("mrt-v1", "vandriest-v1")
_NON_WALL_BOUNDARIES = ("periodic", "inlet", "outlet", "slip")


def _wall_mask(session: Session, spec: Dict[str, Any]) -> np.ndarray:
    """Build a 3D boolean mask combining obstacle solids and no-slip domain-face walls."""
    solid = getattr(session.flow, "solid", None)
    if solid is not None:
        mask = solid.detach().cpu().numpy().astype(bool, copy=True)
    else:
        mask = np.zeros(tuple(session.flow.resolution), dtype=bool)
    if spec.get("boundary_set"):
        face_walls = [c["type"] == "wall" for c in conditions(spec)]
    else:
        types = spec.get("boundaries", ["inlet", "outlet", "periodic", "periodic", "wall", "slip"])
        face_walls = [kind not in _NON_WALL_BOUNDARIES for kind in types]
    for face, is_wall in enumerate(face_walls):
        if not is_wall:
            continue
        axis, side = face // 2, face % 2
        idx = [slice(None)] * mask.ndim
        idx[axis] = -1 if side else 0
        mask[tuple(idx)] = True
    return mask


def make_v06_session(spec: Dict[str, Any], device: str = "cpu") -> Session:
    """Create a live Hawa Session supporting standard, mrt-v1, and vandriest-v1 collisions."""
    collision_name = spec.get("collision", "regularized")
    if collision_name not in EXTENDED_COLLISIONS:
        return Session(spec, device)
    if collision_name == "vandriest-v1" and spec.get("moving_bodies"):
        raise ValueError("vandriest-v1 does not support moving_bodies because wall distance is static")

    proxy_spec = dict(spec)
    proxy_spec["collision"] = "regularized"
    session = Session(proxy_spec, device)
    tau = session.flow.units.relaxation_parameter_lu

    if collision_name == "mrt-v1":
        session.solver.collision = MRTCollisionV1(tau)
    else:
        session.solver.collision = VanDriestSmagorinskyV1(
            tau,
            dx=float(spec["dx"]),
            viscosity=float(spec["viscosity"]),
            solid=_wall_mask(session, spec),
        )
    session.spec = json.loads(canonical(spec))
    session.key = case_key(session.spec)
    return session


def slice_with_vectors(session: Session, request: Dict[str, Any]) -> Dict[str, Any]:
    """Sample a slice and true 3D velocity vectors from a single atomic session snapshot."""
    axis = int(request.get("axis", 2))
    fields = session.fields(bool(request.get("mean", False)), with_provenance=True)
    shape = fields["pressure"].shape

    if len(shape) == 2:
        coordinates = list(np.ndindex(shape))
        dimensions = list(shape)
    else:
        if axis not in (0, 1, 2):
            raise ValueError("Slice axis must be 0, 1 or 2")
        index = int(request.get("index", shape[axis] // 2))
        if not (0 <= index < shape[axis]):
            raise ValueError("Slice index outside domain")
        remaining = [a for a in range(3) if a != axis]
        coordinates = []
        for i in np.ndindex(tuple(shape[a] for a in remaining)):
            p = [0, 0, 0]
            p[remaining[0]] = i[0]
            p[remaining[1]] = i[1]
            p[axis] = index
            coordinates.append(tuple(p))
        dimensions = [shape[a] for a in remaining]

    name = request.get("field", "speed")
    if name not in ("speed", "pressure", "density"):
        raise ValueError("Slice field must be speed, pressure or density")

    sampled = sample_arrays(fields, coordinates)
    return {
        "shape": dimensions,
        "coordinates": [list(p) + [0] * (3 - len(p)) for p in coordinates],
        "values": [p[name] if p else 0.0 for p in sampled],
        "valid": [p is not None for p in sampled],
        "vectors": [
            list(p["velocity"]) + [0.0] * (3 - len(p["velocity"])) if p else [0.0, 0.0, 0.0]
            for p in sampled
        ],
        "field": name,
        "steps": fields["snapshot"]["steps"],
        "session": fields["snapshot"]["session"],
        "physical_time": fields["snapshot"]["physical_time"],
    }


def dispatch_v06(request: Dict[str, Any]) -> Dict[str, Any]:
    """Dispatch a Hawa request with v0.6 collision creation and slice vector enrichment."""
    if not isinstance(request, dict) or "op" not in request:
        raise ValueError("Request must be a dict containing 'op'")
    op = request["op"]
    if op == "create_v06" or (
        op == "create" and isinstance(request.get("case"), dict) and request["case"].get("collision") in EXTENDED_COLLISIONS
    ):
        session = make_v06_session(request["case"], request.get("device", "auto"))
        with REGISTRY_LOCK:
            SESSIONS[session.id] = session
        return session.status()
    if op == "slice_v06":
        if "session_obj" in request:
            session = request["session_obj"]
            if not isinstance(session, Session):
                raise ValueError("slice_v06 'session_obj' must be a live Session")
            return slice_with_vectors(session, request)
        sid = request.get("session")
        if not isinstance(sid, str) or not sid:
            raise ValueError("slice_v06 requires a session ID in 'session' or a live Session in 'session_obj'")
        with REGISTRY_LOCK:
            if sid not in SESSIONS:
                raise KeyError(f"Unknown session: {sid}")
            session = SESSIONS[sid]
        return slice_with_vectors(session, request)
    return dispatch(request)


def dispatch_v06_json(payload: str) -> str:
    """JSON wrapper for dispatch_v06."""
    try:
        data = json.loads(payload)
        return json.dumps({"ok": True, "result": dispatch_v06(data)}, allow_nan=False)
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)})

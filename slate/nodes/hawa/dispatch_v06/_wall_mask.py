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

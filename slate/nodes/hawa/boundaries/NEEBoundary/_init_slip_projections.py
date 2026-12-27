def _init_slip_projections(self, plan: Dict[str, Any], f: Any, device: Any) -> List[Any]:
    slip_projections = []
    coords = np.array(np.unravel_index(plan['indices'], tuple(f.resolution)))
    e = np.asarray(f.stencil.e)
    for face, c in enumerate(plan['conditions']):
        if c['type'] != 'slip':
            continue
        axis = face // 2
        edge = coords[axis] == (f.resolution[axis] - 1 if face % 2 else 0)
        reflected = e.copy()
        reflected[:, axis] *= -1
        reflection = [int(np.flatnonzero(np.all(e == v, axis=1))[0]) for v in reflected]
        slip_projections.append((axis, torch.tensor(edge, device=device), reflection))
    return slip_projections

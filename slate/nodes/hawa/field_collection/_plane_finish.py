def _plane_finish(vertices_map: Dict[Any, int], classes: Dict[str, Any], levels: Any, sample_fn: Any, origin: np.ndarray, basis: np.ndarray, dx: float, rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    vertices = np.asarray(list(vertices_map), float).reshape(-1, 3)
    values, valid = [], []
    for start in range(0, len(vertices), 8192):
        v, ok, _, _ = sample_fn(vertices[start:start + 8192])
        values.extend(v); valid.extend(ok)
    values = np.asarray(values); valid = np.asarray(valid, bool)
    classes = {k: list(v) for k, v in classes.items()}
    rejected = [f for f in classes['fluid'] if not valid[list(f)].all()]
    classes['fluid'] = [f for f in classes['fluid'] if valid[list(f)].all()]
    if rejected:
        centers = vertices[np.asarray(rejected)].mean(axis=1)
        owner = np.concatenate([sample_fn(centers[start:start + 8192])[3] for start in range(0, len(centers), 8192)])
        solid = np.zeros(len(centers), bool)
        for row in rows:
            ids = np.flatnonzero(owner == row['order'])
            if len(ids):
                local = np.rint((origin + centers[ids] @ basis * dx - row['origin']) @ row['basis'].T / row['dx']).astype(int)
                solid[ids] = row['display'][tuple(np.clip(local, 0, row['shape'] - 1).T)]
        for face, flag in zip(rejected, solid):
            classes['solid' if flag else 'invalid'].append(face)
    lines = []
    for level in levels:
        for a, b, c in classes['fluid']:
            cut = [(vertices[x] + (level - values[x]) / (values[y] - values[x]) * (vertices[y] - vertices[x])).tolist()
                   for x, y in ((a, b), (b, c), (c, a)) if (values[x] <= level) != (values[y] <= level)]
            if len(cut) == 2:
                lines.append(cut)
            if len(lines) > 100000:
                raise ValueError('Contours exceed 100000 segments; reduce levels or resolution')
    def area(faces):
        f = np.asarray(faces, int).reshape(-1, 3)
        return float(np.linalg.norm(np.cross(vertices[f[:, 1]] - vertices[f[:, 0]], vertices[f[:, 2]] - vertices[f[:, 0]]), axis=1).sum() / 2.0)
    return dict(
        mesh_vertices=vertices.tolist(),
        mesh_faces=classes['fluid'],
        mesh_values=values.tolist(),
        lines=lines,
        solid_faces=classes['solid'],
        invalid_faces=classes['invalid'],
        no_data_faces=classes['no_data'],
        class_areas={k: area(v) for k, v in classes.items()},
        display_reconstruction="Halfway mask partition; samples are valid inside a fluid node's half-cell and interpolate fluid nodes only. Solid, invalid (no derivative stencil or a rejected corner) and no-data pieces are listed separately; areas are in grid units squared."
    )

def _march_cell_tets(pts: np.ndarray, v: np.ndarray, level: float, base_idx: int, cur_faces: int, max_faces: int) -> Tuple[List[Any], List[Any]]:
    new_verts: List[Any] = []
    new_faces: List[Any] = []
    for tet in TETRA:
        polygon = [
            pts[a] + (level - v[a]) / (v[b] - v[a]) * (pts[b] - pts[a])
            for a, b in itertools.combinations(tet, 2)
            if (v[a] <= level) != (v[b] <= level)
        ]
        if len(polygon) < 3:
            continue
        polygon = np.unique(np.round(polygon, 12), axis=0)
        if len(polygon) < 3:
            continue
        center = polygon.mean(axis=0)
        u = polygon[0] - center
        u /= np.linalg.norm(u)
        normal = np.cross(polygon[1] - polygon[0], polygon[2] - polygon[0])
        norm = np.linalg.norm(normal)
        if norm < 1e-12:
            continue
        w = np.cross(normal / norm, u)
        angles = np.arctan2((polygon - center) @ w, (polygon - center) @ u)
        polygon = polygon[np.argsort(angles)]
        start = base_idx + len(new_verts)
        new_verts.extend(polygon.tolist())
        new_faces.extend([start, start + j, start + j + 1] for j in range(1, len(polygon) - 1))
        if cur_faces + len(new_faces) > max_faces:
            raise ValueError('Isosurface exceeds face budget. Increase stride or restrict the domain.')
    return new_verts, new_faces

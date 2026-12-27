def _dedup_triangles(raw_tris: np.ndarray) -> Dict[str, Any]:
    if raw_tris.ndim != 3 or raw_tris.shape[1:] != (3, 3) or len(raw_tris) == 0:
        raise ValueError('Mesh contains no triangles')
    if len(raw_tris) > MAX_TRIANGLES:
        raise ValueError('Mesh exceeds maximum triangle count of {}'.format(MAX_TRIANGLES))
    if not np.isfinite(raw_tris).all():
        raise ValueError('Mesh vertices must be finite')
    flat = raw_tris.reshape(-1, 3)
    vert_map: Dict[Tuple[float, float, float], int] = {}
    vertices: List[List[float]] = []
    indices: List[int] = []
    for row in flat:
        key = (float(row[0]), float(row[1]), float(row[2]))
        idx = vert_map.get(key)
        if idx is None:
            idx = len(vertices)
            if idx >= MAX_VERTICES:
                raise ValueError('Mesh exceeds maximum vertex count of {}'.format(MAX_VERTICES))
            vert_map[key] = idx
            vertices.append([key[0], key[1], key[2]])
        indices.append(idx)
    triangles = [indices[i:i + 3] for i in range(0, len(indices), 3)]
    return {'vertices_m': vertices, 'triangles': triangles}

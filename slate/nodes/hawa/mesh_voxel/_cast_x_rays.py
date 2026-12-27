def _cast_x_rays(vertices: np.ndarray, faces: np.ndarray, pairs: List[Tuple[int, int]], ys: np.ndarray, zs: np.ndarray, dx: float, checkpoint: Any = None) -> List[List[Tuple[float, int]]]:
    rays = np.array([[ys[j], zs[k]] for j, k in pairs])
    intersections = [[] for _ in pairs]
    for face in faces:
        if checkpoint is not None:
            checkpoint(0)
        triangle = vertices[face]
        a, b, c = triangle[:, 1:]
        v, w = b - a, c - a
        determinant = v[0] * w[1] - v[1] * w[0]
        if abs(determinant) <= dx * dx * 1e-14:
            continue
        offset = rays - a
        u = (offset[:, 0] * w[1] - offset[:, 1] * w[0]) / determinant
        t = (v[0] * offset[:, 1] - v[1] * offset[:, 0]) / determinant
        selected = np.flatnonzero((u >= -1e-10) & (t >= -1e-10) & (u + t <= 1.0 + 1e-10))
        for ray in selected:
            x = triangle[0, 0] + u[ray] * (triangle[1, 0] - triangle[0, 0]) + t[ray] * (triangle[2, 0] - triangle[0, 0])
            intersections[ray].append((float(x), 1 if determinant > 0 else -1))
    return intersections

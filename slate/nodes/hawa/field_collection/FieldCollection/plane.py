def plane(self, points: Any, shape: Any, levels: Any) -> Dict[str, Any]:
    from hawa.fields import contours
    points = np.asarray(points, float)
    vertices = {}
    classes = dict(fluid=[], solid=[], invalid=[], no_data=[])

    def emit(fragment, kind):
        ids = [vertices.setdefault(tuple(np.round(v, 9)), len(vertices)) for v in fragment]
        for k in range(1, len(ids) - 1):
            if np.linalg.norm(np.cross(fragment[k] - fragment[0], fragment[k + 1] - fragment[0])) > 1e-14:
                classes[kind].append((ids[0], ids[k], ids[k + 1]))
        if len(vertices) > 100000:
            raise ValueError('Clipped plane exceeds 100000 vertices; reduce resolution or domains')

    contours(points, np.zeros(len(points)), np.zeros(len(points), bool), shape, levels, self.checkpoint)
    nx, ny = shape
    for i in range(nx - 1):
        self.checkpoint(i)
        for j in range(ny - 1):
            a = i * ny + j
            for tri in ((a, a + ny, a + ny + 1), (a, a + ny + 1, a + 1)):
                remaining = [list(points[list(tri)])]
                for row in self.rows:
                    next_parts = []
                    for poly in remaining:
                        inside, outside = _plane_partition(poly, self.origin, self.basis, self.dx, row)
                        next_parts.extend(outside)
                        if len(inside) < 3:
                            continue
                        for frag, kind in _plane_clip_row(inside, self.origin, self.basis, self.dx, row):
                            emit(np.asarray(frag), kind)
                    remaining = next_parts
                    if not remaining:
                        break
                for frag in remaining:
                    emit(np.asarray(frag), 'no_data')
    return _plane_finish(vertices, classes, levels, self.sample, self.origin, self.basis, self.dx, self.rows)

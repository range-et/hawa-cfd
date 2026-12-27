def _plane_partition(poly: Any, origin: np.ndarray, basis: np.ndarray, dx: float, row: Dict[str, Any]) -> Tuple[List[Any], List[Any]]:
    def split(polygon, axis, side):
        p = np.asarray(polygon)
        world = origin + p @ basis * dx
        q = (world - row['origin']) @ row['basis'][axis] / row['dx']
        distance = q if side == 0 else row['shape'][axis] - 1 - q
        inside = []
        outside = []
        for i in range(len(p)):
            j = (i + 1) % len(p)
            a, b = distance[i], distance[j]
            if a >= -1e-10:
                inside.append(p[i])
            else:
                outside.append(p[i])
            if (a >= -1e-10) != (b >= -1e-10):
                inter = p[i] + a / (a - b) * (p[j] - p[i])
                inside.append(inter)
                outside.append(inter)
        return inside, outside

    inside = [np.array(pt) for pt in poly]
    outside = []
    axes = range(2 if row.get('flat') else 3)
    for axis in axes:
        for side in (0, 1):
            if len(inside) < 3:
                return [], outside
            inside, part = split(inside, axis, side)
            if len(part) >= 3:
                outside.append(part)
    return inside, outside

def body_radius(body: Dict[str, Any]) -> float:
    g = body['geometry']
    center = np.asarray(g.get('center', body['pivot']))
    pivot = np.asarray(body['pivot'])
    
    if g['type'] == 'sphere':
        radius = float(g['radius'])
        return float(np.linalg.norm(center - pivot) + radius)
    elif g['type'] == 'cylinder':
        radius = math.hypot(float(g['radius']), float(g['length']) / 2.0)
        return float(np.linalg.norm(center - pivot) + radius)
    else:
        lo = np.asarray(g['origin'])
        hi = lo + (np.asarray(g['shape']) - 1) * g['spacing']
        corners = np.array([
            [lo[0], lo[1], lo[2]],
            [lo[0], lo[1], hi[2]],
            [lo[0], hi[1], lo[2]],
            [lo[0], hi[1], hi[2]],
            [hi[0], lo[1], lo[2]],
            [hi[0], lo[1], hi[2]],
            [hi[0], hi[1], lo[2]],
            [hi[0], hi[1], hi[2]]
        ])
        distances = np.linalg.norm(corners - pivot, axis=1)
        return float(np.max(distances))

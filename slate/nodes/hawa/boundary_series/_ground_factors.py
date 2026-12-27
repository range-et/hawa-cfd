def _ground_factors(points: np.ndarray, parent: Dict[str, Any], active: np.ndarray, n: np.ndarray, dx: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray, Any, Any]:
    pts = points.copy()
    factors = np.ones((len(pts), 3))
    ground = (pts[:, 2] < 0) & (pts[:, 2] >= -0.5 - 1e-9) & active
    height = None
    z0 = None
    if ground.any():
        c = parent.get('neutral_precursor')
        if not c:
            raise ValueError('Child below parent sampling planes requires a declared neutral wall law')
        height = (pts[ground, 2] + 0.5) * dx
        import hawa.roughness as _roughness
        rough = _roughness.grid(parent)
        xy = np.clip(pts[ground, :2], 0, n[:2] - 1)
        lower = np.floor(xy).astype(int)
        upper = np.minimum(lower + 1, n[:2] - 1)
        weight = xy - lower
        z0 = sum(
            np.prod(np.where(corner, weight, 1 - weight), axis=1) *
            rough[tuple(np.where(corner, upper, lower).T)]
            for corner in itertools.product((0, 1), repeat=2)
        )
        factors[ground, :2] = (np.log1p(height / z0) / np.log1p(0.5 * dx / z0))[:, None]
        factors[ground, 2] = height / (0.5 * dx)
        pts[ground, 2] = 0.0
    return ground, factors, pts, height, z0

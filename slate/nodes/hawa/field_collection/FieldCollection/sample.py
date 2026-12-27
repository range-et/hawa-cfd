def sample(self, points: Any, mask: str = 'invalid') -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    points = np.asarray(points, float)
    if points.ndim != 2 or points.shape[1] != 3 or len(points) > 10000 or not np.isfinite(points).all():
        raise ValueError('Use at most 10000 finite three-coordinate samples')
    world = self.origin + points @ self.basis * self.dx
    values = np.zeros(len(points))
    velocity = np.zeros((len(points), 3))
    valid = np.zeros(len(points), bool)
    owner = np.full(len(points), -1, int)
    for row in self.rows:
        self.checkpoint(0)
        p = (world - row['origin']) @ row['basis'].T / row['dx']
        n = row['shape']
        if row.get('flat'):
            p[:, 2] = 0.0
        inside = (owner < 0) & np.all(p >= -1e-9, axis=1) & np.all(p <= n - 1 + 1e-9, axis=1)
        ids = np.flatnonzero(inside)
        if not len(ids):
            continue
        owner[ids] = row['order']
        p_clipped = np.clip(p[ids], 0, n - 1)
        corners, weights, ok = lattice_weights(row[mask], p_clipped)
        u = np.zeros((len(ids), 3))
        v = np.zeros(len(ids))
        for c in range(weights.shape[1]):
            ix = corners[c]
            v += weights[:, c] * row['values'][tuple(ix.T)]
            u += weights[:, c, None] * row['fields']['velocity'][:, ix[:, 0], ix[:, 1], ix[:, 2]].T
        values[ids] = np.where(ok, v, 0.0)
        velocity[ids] = u @ row['basis'] @ self.basis.T
        valid[ids] = ok
    velocity[~valid] = 0.0
    return values, valid, velocity, owner

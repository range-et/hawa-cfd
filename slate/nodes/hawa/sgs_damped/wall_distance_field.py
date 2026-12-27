def wall_distance_field(solid: Any, dx: float) -> np.ndarray:
    mask = np.asarray(solid, dtype=bool)
    if mask.ndim != 3:
        raise ValueError('solid must be a 3D boolean array')
    if not all(s >= 1 for s in mask.shape):
        raise ValueError('solid must be a 3D boolean array')
    if not isinstance(dx, (int, float)) or isinstance(dx, bool) or not math.isfinite(dx) or dx <= 0:
        raise ValueError('dx must be a positive finite number')
    
    if not np.any(mask):
        return np.full(mask.shape, np.inf, dtype=np.float64)
    
    # Initialize squared distance: 0 where solid, finite sentinel where fluid
    sentinel = float(sum(s * s for s in mask.shape)) + 1.0
    sq_dist = np.where(mask, 0.0, sentinel)
    
    # Helper: 1D squared distance transform using FH algorithm
    def fdist1d(a):
        n = len(a)
        d = np.zeros(n, dtype=np.float64)
        k = 0
        v = np.zeros(n, dtype=np.int64)
        z = np.zeros(n + 1, dtype=np.float64)
        v[0] = 0
        z[0] = -np.inf
        z[1] = np.inf
        for q in range(1, n):
            s = ((a[q] + q*q) - (a[v[k]] + v[k]*v[k])) / (2*q - 2*v[k])
            while s <= z[k] and k > 0:
                k -= 1
                s = ((a[q] + q*q) - (a[v[k]] + v[k]*v[k])) / (2*q - 2*v[k])
            k += 1
            v[k] = q
            z[k] = s
            z[k+1] = np.inf
        k = 0
        for q in range(n):
            while z[k+1] < q:
                k += 1
            d[q] = (q - v[k])**2 + a[v[k]]
        return d
    
    # Apply along axis 0
    for i in range(mask.shape[1]):
        for j in range(mask.shape[2]):
            sq_dist[:, i, j] = fdist1d(sq_dist[:, i, j])
    
    # Apply along axis 1
    for i in range(mask.shape[0]):
        for j in range(mask.shape[2]):
            sq_dist[i, :, j] = fdist1d(sq_dist[i, :, j])
    
    # Apply along axis 2
    for i in range(mask.shape[0]):
        for j in range(mask.shape[1]):
            sq_dist[i, j, :] = fdist1d(sq_dist[i, j, :])
    
    # Convert to physical half-cell wall distance
    return np.maximum(np.sqrt(sq_dist) - 0.5, 0.0) * float(dx)

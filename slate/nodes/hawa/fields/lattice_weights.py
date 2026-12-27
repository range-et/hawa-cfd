def lattice_weights(mask: np.ndarray, points: Any) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    points = np.asarray(points, float).reshape(-1, mask.ndim)
    n = np.array(mask.shape)
    count = len(points)
    finite = np.isfinite(points).all(axis=1)
    inside = finite & np.all(np.where(np.isfinite(points), points, -1) >= 0, axis=1) & np.all(np.where(np.isfinite(points), points, np.inf) <= n - 1, axis=1)
    p = np.where(inside[:, None], points, 0.0)
    lo = np.minimum(np.floor(p).astype(int), n - 1)
    hi = np.minimum(lo + 1, n - 1)
    w = p - lo
    corners = np.zeros((2 ** mask.ndim, count, mask.ndim), int)
    weights = np.zeros((count, 2 ** mask.ndim))
    near = np.zeros(count, bool)
    for c, corner in enumerate(itertools.product((0, 1), repeat=mask.ndim)):
        ix = np.where(corner, hi, lo)
        fluid = ~mask[tuple(ix.T)]
        weights[:, c] = np.prod(np.where(corner, w, 1 - w), axis=1) * fluid
        near |= fluid & np.all(np.abs(p - ix) <= 0.5 + 1e-9, axis=1)
        corners[c] = ix
    valid = inside & near
    support = weights.sum(axis=1)
    weights = np.where(valid[:, None], weights / np.maximum(support, 1e-30)[:, None], 0.0)
    return corners, weights, valid

def _interp_grid_point(u: np.ndarray, p: np.ndarray, axis_arrays: List[np.ndarray], solid_mask: Any, ndim: int, loc: Any) -> Tuple[List[float], float]:
    pt = np.asarray(loc[:ndim], float)
    idx, frac = [], []
    for d in range(ndim):
        lo, hi = float(axis_arrays[d][0]), float(axis_arrays[d][-1])
        if not (np.isfinite(lo) and np.isfinite(hi)):
            raise ValueError(f'Axis {d} contains non-finite bounds')
        if not (lo - 1e-12 <= pt[d] <= hi + 1e-12):
            raise ValueError(f'Probe coordinate {pt.tolist()} lies outside Hawa grid bounds')
        clamped = min(max(float(pt[d]), lo), hi)
        i = max(0, min(int(np.searchsorted(axis_arrays[d], clamped, side='right')) - 1, u.shape[d + 1] - 2))
        idx.append(i)
        frac.append((clamped - float(axis_arrays[d][i])) / (float(axis_arrays[d][i + 1]) - float(axis_arrays[d][i])))
    
    u_val = np.zeros(ndim, float)
    p_val = 0.0
    
    for corner in range(1 << ndim):
        w = 1.0
        c_idx = []
        for d in range(ndim):
            bit = (corner >> d) & 1
            w *= frac[d] if bit else (1.0 - frac[d])
            c_idx.append(idx[d] + bit)
        if solid_mask is not None and w > 1e-12 and bool(solid_mask[tuple(c_idx)]):
            raise ValueError(f'Probe coordinate {pt.tolist()} touches solid/invalid Hawa node')
        u_val += w * u[(slice(None),) + tuple(c_idx)]
        p_val += w * float(p[tuple(c_idx)])
    
    if not np.isfinite(u_val).all() or not math.isfinite(p_val):
        raise ValueError(f'Non-finite interpolated field at probe {pt.tolist()}')
    
    return (
        [float(u_val[0]), float(u_val[1]), float(u_val[2]) if ndim == 3 else 0.0],
        float(p_val)
    )

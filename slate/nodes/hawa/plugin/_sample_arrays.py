def _sample_arrays(fields: Any, points: Any) -> List[Any]:
    from hawa.fields import display_solid, lattice_weights
    shape = fields['pressure'].shape
    ndim = len(shape)
    rows = [np.asarray(p, dtype=float)[:ndim] for p in points]
    usable = [len(p) == ndim for p in rows]
    coords = np.array([p if ok else np.full(ndim, np.nan) for p, ok in zip(rows, usable)]).reshape(len(rows), ndim)
    corners, weights, valid = lattice_weights(display_solid(fields), coords)
    results = []
    for i in range(len(rows)):
        if not valid[i]:
            results.append(None)
            continue
        v, p, rho = np.zeros(ndim), 0.0, 0.0
        for c, w in enumerate(weights[i]):
            index = tuple(int(x) for x in corners[c, i])
            v += w * fields['velocity'][(slice(None), *index)]
            p += w * float(fields['pressure'][index])
            rho += w * float(fields['density'][index])
        results.append({
            'velocity': list(v) + [0.0] * (3 - len(v)),
            'pressure': p,
            'density': rho,
            'speed': float(np.linalg.norm(v))
        })
    return results

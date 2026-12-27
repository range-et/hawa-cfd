def _close_seams_inserts(keys: np.ndarray, welded: np.ndarray, checkpoint: Any) -> Dict[Any, List[int]]:
    edges = np.concatenate([welded[:, [0, 1]], welded[:, [1, 2]], welded[:, [2, 0]]])
    pairs, count = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    naked = pairs[(count == 1) & (pairs[:, 0] != pairs[:, 1])]
    if not len(naked):
        return {}
    ends = np.unique(naked)
    h = float(np.linalg.norm(keys[naked[:, 1]] - keys[naked[:, 0]], axis=1).max())
    buckets: Dict[tuple, List[int]] = {}
    for p in ends:
        key = tuple(np.floor(keys[p] / h).astype(int))
        buckets.setdefault(key, []).append(int(p))
    inserts: Dict[tuple, List[int]] = {}
    for e, (a, b) in enumerate(naked):
        if e % 64 == 0:
            checkpoint(e)
        start, end = keys[a], keys[b]
        d = end - start
        near = [p for o in itertools.product((-1, 0, 1), repeat=3)
                for p in buckets.get(tuple(np.floor(start / h).astype(int) + o), ())]
        q = keys[near]
        t = (q - start) @ d / (d @ d)
        on = (t > 1e-9) & (t < 1.0 - 1e-9) & (np.linalg.norm(start + t[:, None] * d - q, axis=1) < 1e-7)
        if on.any():
            idx = np.flatnonzero(on)[np.argsort(t[on])]
            inserts[(int(a), int(b))] = [near[i] for i in idx]
    return inserts

def _iso_classify_grid(axes: Any, lo: np.ndarray, h: float, walls: Any, sample_fn: Any, checkpoint: Any, total_budget: int, max_budget: int = 250000) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]:
    from hawa.fields import cell_corners
    added = math.prod(len(a) for a in axes)
    new_budget = total_budget + added
    if new_budget > max_budget:
        raise ValueError('Multi-domain isosurface exceeds 250000 display samples; change stride or select fewer frames')
    points = lo + np.stack(np.meshgrid(*axes, indexing='ij'), -1).reshape(-1, 3) * h
    values = []
    valid = []
    for start in range(0, len(points), 8192):
        checkpoint(start)
        v, ok, _, _ = sample_fn(points[start:start + 8192])
        values.extend(v)
        valid.extend(ok)
    size = tuple(len(a) for a in axes)
    values = np.asarray(values).reshape(size)
    valid = np.asarray(valid, bool).reshape(size)
    reached = np.zeros(tuple(n - 1 for n in size), bool)
    for t, reach in walls:
        t_sub = t[np.searchsorted(t[:, 0], axes[0][0] - reach[0]):np.searchsorted(t[:, 0], axes[0][-1] + reach[0], 'right')]
        first = [np.searchsorted(a, t_sub[:, k] - reach[k] + 1e-9, 'right') - 1 for k, a in enumerate(axes)]
        last = [np.searchsorted(a, t_sub[:, k] + reach[k] - 1e-9, 'left') - 1 for k, a in enumerate(axes)]
        for offset in itertools.product(*[range(int(np.max(b - a, initial=0)) + 1) for a, b in zip(first, last)]):
            ix = [a + o for a, o in zip(first, offset)]
            keep = np.all([(i <= b) & (i >= 0) & (i < n) for i, b, n in zip(ix, last, reached.shape)], axis=0)
            reached[tuple(i[keep] for i in ix)] = True
    ok = cell_corners(valid)
    return values, valid, ok.all(axis=0) & ~reached, ok.any(axis=0) | reached, new_budget

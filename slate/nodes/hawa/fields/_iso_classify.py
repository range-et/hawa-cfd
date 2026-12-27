def _iso_classify(axes: Any, total: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    lo = np.ix_(*[a[:-1] for a in axes])
    hi = np.ix_(*[a[1:] + 1 for a in axes])
    masked = sum(
        (-1) ** (3 - sum(c)) * total[tuple(h if k else l for k, l, h in zip(c, lo, hi))]
        for c in itertools.product((0, 1), repeat=3)
    )
    size = np.prod(np.meshgrid(*[np.diff(a) + 1 for a in axes], indexing='ij'), axis=0)
    return masked == 0, masked < size

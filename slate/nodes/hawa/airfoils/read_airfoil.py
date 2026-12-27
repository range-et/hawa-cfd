def read_airfoil(path: Any) -> Dict[str, Any]:
    p = Path(path)
    if p.stat().st_size > 2_000_000:
        raise ValueError('Coordinate file exceeds 2 MB')
    text = p.read_text(encoding='utf-8-sig')
    lines = [line.strip().replace(',', ' ') for line in text.splitlines() if line.strip()]
    rows = []
    for line in lines:
        parts = line.split()
        if len(parts) == 2:
            try:
                rows.append([float(parts[0]), float(parts[1])])
            except ValueError:
                continue
    xy = np.array(rows, dtype=float)
    if xy.ndim != 2 or xy.shape[1] != 2 or len(xy) < 5 or not np.isfinite(xy).all():
        raise ValueError('Expected finite two-column airfoil coordinates')
    # Detect Lednicer by inspecting xy[0] directly
    if np.all(xy[0] >= 2) and np.all(xy[0] == np.floor(xy[0])):
        nu, nl = map(int, xy[0])
        xy = xy[1:]
        if len(xy) != nu + nl:
            raise ValueError('Lednicer point counts do not match')
        xy = np.concatenate((xy[:nu][::-1], xy[nu:]))
    # Deduplicate consecutive points <= 1e-12 apart
    if len(xy) > 1:
        mask = np.ones(len(xy), dtype=bool)
        for i in range(1, len(xy)):
            if np.linalg.norm(xy[i] - xy[i-1]) <= 1e-12:
                mask[i] = False
        xy = xy[mask]
    if len(xy) < 5:
        raise ValueError('Expected finite two-column airfoil coordinates')
    if len(xy) > 10000:
        raise ValueError('Limit airfoils to 10000 coordinates')
    chord = np.ptp(xy[:, 0])
    if chord <= 0:
        raise ValueError('Airfoil chord must be positive')
    xy[:, 0] -= xy[:, 0].min()
    xy /= chord
    return {'name': p.stem, 'coordinates': xy.tolist(), 'source': str(p.resolve()), 'original_text': text}

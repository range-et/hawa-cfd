def read_polar(path: Any, reynolds: Optional[float] = None, mach: Optional[float] = None) -> Dict[str, Any]:
    p = Path(path)
    if p.stat().st_size > 5_000_000:
        raise ValueError('Polar file exceeds 5 MB')
    text = p.read_text(encoding='utf-8-sig')
    lines = text.splitlines()
    rows = []
    header = None
    for line in lines:
        tokens = line.strip().lower().replace(',', ' ').split()
        if 'alpha' in tokens and 'cl' in tokens and 'cd' in tokens:
            header = tokens
            continue
        if header is None:
            continue
        try:
            values = [float(v) for v in tokens]
        except ValueError:
            continue
        if len(values) != len(header):
            continue
        row = dict(zip(header, values))
        rows.append([row['alpha'], row['cl'], row['cd'], row.get('cm', None)])
    if not rows:
        raise ValueError('Expected headers alpha, cl, cd and optional cm')
    if any(not np.isfinite(r[:3]).all() or r[2] < 0.0 or (r[3] is not None and not np.isfinite(r[3])) for r in rows):
        raise ValueError('Polar values must be finite with nonnegative drag')
    rows.sort(key=lambda r: r[0])
    if len(set(r[0] for r in rows)) != len(rows):
        raise ValueError('Select one polar: duplicate angles found')
    if reynolds is not None and (not np.isfinite(reynolds) or reynolds <= 0.0):
        raise ValueError('Reynolds number must be positive')
    if mach is not None and (not np.isfinite(mach) or mach < 0.0):
        raise ValueError('Mach must be nonnegative')
    return {
        'source': str(p.resolve()),
        'reynolds': reynolds,
        'mach': mach,
        'columns': ['alpha', 'cl', 'cd', 'cm'],
        'rows': rows,
        'conditions': 'User supplied. Match Reynolds number, Mach and transition before comparing.'
    }

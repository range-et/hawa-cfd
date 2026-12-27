def trace_result(seeds: Any, follow: Any, colour: Any) -> Dict[str, Any]:
    paths = []
    values = []
    valid = []
    reasons = []
    total = 0
    for seed in seeds:
        path, reason = follow(seed)
        total += len(path)
        if total > 100000:
            raise ValueError('Flow display exceeds 100000 points. Reduce seeds or steps.')
        samples = colour(path) if path else []
        paths.append(path)
        reasons.append(reason)
        values.append([float(v) for v, ok in samples])
        valid.append([bool(ok) for v, ok in samples])
    return {'paths': paths, 'values': values, 'valid': valid, 'reasons': reasons}

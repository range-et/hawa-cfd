def _dispatch_streamlines(session: Any, request: Any) -> Dict[str, Any]:
    fields = session.fields(request.get('mean', False))
    paths = []
    for seed in request['seeds'][:200]:
        p = np.asarray(seed, dtype=float)
        points = [p.tolist()]
        for _ in range(min(1000, max(1, int(request.get('steps', 100))))):
            value = sample_arrays(fields, [p])[0]
            if value is None or value['speed'] < 1e-12:
                break
            delta = np.asarray(value['velocity'])[:len(p)] / value['speed'] * 0.4
            midpoint = sample_arrays(fields, [p + delta / 2])[0]
            if midpoint is None or midpoint['speed'] < 1e-12:
                break
            p += np.asarray(midpoint['velocity'])[:len(p)] / midpoint['speed'] * 0.4
            if sample_arrays(fields, [p])[0] is None:
                break
            points.append(p.tolist())
        paths.append(points)
    return {'paths': paths}

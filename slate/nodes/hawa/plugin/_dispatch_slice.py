def _dispatch_slice(session: Any, request: Any) -> Dict[str, Any]:
    axis = int(request.get('axis', 2))
    fields = session.fields(request.get('mean', False), with_provenance=True)
    shape = fields['pressure'].shape

    if len(shape) == 2:
        axis = 2
        index = 0
        coordinates = list(np.ndindex(shape))
    else:
        if axis not in (0, 1, 2):
            raise ValueError('Slice axis must be 0, 1 or 2')
        index = int(request.get('index', shape[axis] // 2))
        if not (0 <= index < shape[axis]):
            raise ValueError('Slice index outside domain')
        remaining = [a for a in range(3) if a != axis]
        coordinates = []
        for i in np.ndindex(tuple(shape[a] for a in remaining)):
            p = [0] * 3
            p[remaining[0]] = i[0]
            p[remaining[1]] = i[1]
            p[axis] = index
            coordinates.append(tuple(p))

    values = sample_arrays(fields, coordinates)
    name = request.get('field', 'speed')
    if name not in ('speed', 'pressure', 'density'):
        raise ValueError('Slice field must be speed, pressure or density')

    dimensions = list(shape) if len(shape) == 2 else [shape[a] for a in range(3) if a != axis]
    coords_out = [list(p) + [0] * (3 - len(p)) for p in coordinates]
    vals_out = [p[name] if p else 0.0 for p in values]
    valid_out = [p is not None for p in values]

    return {
        'shape': dimensions,
        'coordinates': coords_out,
        'values': vals_out,
        'valid': valid_out,
        'field': name,
        'steps': fields['snapshot']['steps'],
        'session': fields['snapshot']['session'],
        'physical_time': fields['snapshot']['physical_time']
    }

def _budget(prepared: Any) -> None:
    if not isinstance(prepared, dict) or not prepared:
        return
    rows = cells = vertices = faces = 0
    for entry in prepared.values():
        if not isinstance(entry, dict) or set(entry) != _KEYS:
            raise ValueError('Prepared candidate fields do not match the executor contract')
        spec, geom = entry['spec'], entry['geometry']
        if not isinstance(spec, dict) or not isinstance(geom, dict):
            raise ValueError('Case and geometry must be dictionaries')
        shape = spec.get('shape')
        if not isinstance(shape, list) or len(shape) != 3 or not all(type(n) is int and n >= 4 for n in shape):
            raise ValueError('Case shape must contain three integer dimensions')
        if (not isinstance(entry['steps'], int) or not (4 <= entry['steps'] <= 100000) or
            not isinstance(entry['body_indices'], dict) or not entry['body_indices'] or
            not isinstance(entry['probes'], list) or
            not isinstance(geom.get('vertices_m'), list) or not geom['vertices_m'] or
            not isinstance(geom.get('triangles'), list)):
            raise ValueError('Prepared candidate counts must be bounded collections')
        rows += entry['steps'] * (len(entry['body_indices']) + len(entry['probes']))
        cells += math.prod(shape)
        vertices += len(geom['vertices_m'])
        faces += len(geom['triangles'])
    if rows > 100000 or cells > 1500000 or vertices > 200000 or faces > 400000:
        raise ValueError('Sweep exceeds aggregate retained-row/grid/mesh budget')

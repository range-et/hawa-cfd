def _geometry_hash(geometry: Any) -> str:
    if not isinstance(geometry, dict):
        raise ValueError('Geometry requires vertices_m and triangles')
    if set(geometry) != {'vertices_m', 'triangles'}:
        raise ValueError('Geometry requires vertices_m and triangles')
    vertices = geometry['vertices_m']
    triangles = geometry['triangles']
    if not (isinstance(vertices, list) and isinstance(triangles, list)):
        raise ValueError('Geometry must contain a bounded nonempty triangle mesh')
    if not (4 <= len(vertices) <= 200000 and 4 <= len(triangles) <= 400000):
        raise ValueError('Geometry must contain a bounded nonempty triangle mesh')
    for v in vertices:
        if not (isinstance(v, list) and len(v) == 3):
            raise ValueError('Geometry vertices must be finite numeric triples')
        for x in v:
            if type(x) not in (int, float) or isinstance(x, bool) or not math.isfinite(x):
                raise ValueError('Geometry vertices must be finite numeric triples')
    n = len(vertices)
    for tri in triangles:
        if not (isinstance(tri, list) and len(tri) == 3):
            raise ValueError('Geometry triangles require three distinct valid integer indices')
        indices = set()
        for i in tri:
            if type(i) is not int or i < 0 or i >= n:
                raise ValueError('Geometry triangles require three distinct valid integer indices')
            indices.add(i)
        if len(indices) != 3:
            raise ValueError('Geometry triangles require three distinct valid integer indices')
    serialized = json.dumps(geometry, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(serialized.encode('utf-8')).hexdigest()

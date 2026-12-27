def load_obj(path: Any) -> Dict[str, Any]:
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError('Mesh file not found: ' + str(file_path))
    if file_path.stat().st_size > MAX_MESH_BYTES:
        raise ValueError('Mesh file exceeds maximum size limit')
    text = file_path.read_text(encoding='utf-8')
    vertices: List[List[float]] = []
    triangles: List[List[int]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            continue
        parts = stripped.split()
        tag = parts[0]
        if tag == 'v':
            if len(parts) < 4:
                raise ValueError('OBJ vertex requires 3 coordinates')
            try:
                coords = [float(parts[1]), float(parts[2]), float(parts[3])]
            except ValueError as exc:
                raise ValueError('Invalid OBJ vertex coordinate') from exc
            if not all(math.isfinite(c) for c in coords):
                raise ValueError('Mesh vertices must be finite')
            if len(vertices) >= MAX_VERTICES:
                raise ValueError('Mesh exceeds maximum vertex count of {}'.format(MAX_VERTICES))
            vertices.append(coords)
        elif tag == 'f':
            if len(parts) < 4:
                raise ValueError('OBJ face requires at least 3 vertices')
            face_idx: List[int] = []
            for token in parts[1:]:
                head = token.split('/')[0]
                try:
                    raw_i = int(head)
                except ValueError as exc:
                    raise ValueError('Invalid OBJ face index') from exc
                idx = raw_i - 1 if raw_i > 0 else len(vertices) + raw_i
                if raw_i == 0 or idx < 0 or idx >= len(vertices):
                    raise ValueError('OBJ face index out of range')
                face_idx.append(idx)
            for k in range(1, len(face_idx) - 1):
                if len(triangles) >= MAX_TRIANGLES:
                    raise ValueError('Mesh exceeds maximum triangle count of {}'.format(MAX_TRIANGLES))
                triangles.append([face_idx[0], face_idx[k], face_idx[k + 1]])
    if not vertices or not triangles:
        raise ValueError('OBJ file contains no mesh geometry')
    return {'vertices_m': vertices, 'triangles': triangles}

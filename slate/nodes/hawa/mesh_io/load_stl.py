def load_stl(path: Any) -> Dict[str, Any]:
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError('Mesh file not found: ' + str(file_path))
    if file_path.stat().st_size > MAX_MESH_BYTES:
        raise ValueError('Mesh file exceeds maximum size limit')
    raw = file_path.read_bytes()
    if len(raw) >= 84:
        n_tri = struct.unpack_from('<I', raw, 80)[0]
        if n_tri > 0 and 84 + 50 * n_tri == len(raw):
            if n_tri > MAX_TRIANGLES:
                raise ValueError('Mesh exceeds maximum triangle count of {}'.format(MAX_TRIANGLES))
            dt = np.dtype([
                ('normal', '<f4', (3,)),
                ('v', '<f4', (3, 3)),
                ('attr', '<u2'),
            ])
            records = np.frombuffer(raw, dtype=dt, count=n_tri, offset=84)
            return _dedup_triangles(records['v'].astype(np.float64))
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError as exc:
        raise ValueError('Invalid or truncated binary STL file') from exc
    tris: List[List[List[float]]] = []
    current: List[List[float]] = []
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) == 4 and parts[0].lower() == 'vertex':
            try:
                pt = [float(parts[1]), float(parts[2]), float(parts[3])]
            except ValueError as exc:
                raise ValueError('Invalid ASCII STL vertex coordinate') from exc
            current.append(pt)
            if len(current) == 3:
                if len(tris) >= MAX_TRIANGLES:
                    raise ValueError('Mesh exceeds maximum triangle count of {}'.format(MAX_TRIANGLES))
                tris.append(current)
                current = []
    if current or not tris:
        raise ValueError('Invalid or empty ASCII STL file')
    return _dedup_triangles(np.asarray(tris, dtype=np.float64))

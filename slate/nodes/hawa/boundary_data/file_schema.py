def file_schema(path: Any) -> Any:
    from hawa.boundary_series import SERIES_MAX_BYTES
    p = Path(path)
    if p.stat().st_size > SERIES_MAX_BYTES:
        raise ValueError('Boundary series exceeds 256 MiB budget')
    with zipfile.ZipFile(p) as z:
        total_expanded = sum(v.file_size for v in z.infolist())
        if total_expanded > SERIES_MAX_BYTES:
            raise ValueError('Expanded boundary series exceeds 256 MiB')
        meta_info = z.getinfo('metadata.npy')
        if meta_info.file_size > 16 * 1024 ** 2:
            raise ValueError('Boundary metadata exceeds 16 MiB')
        with z.open('metadata.npy') as f:
            metadata = np.load(f, allow_pickle=False)
            return json.loads(str(metadata.item())).get('schema')

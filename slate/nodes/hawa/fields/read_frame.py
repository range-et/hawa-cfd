def read_frame(path: Any) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    with zipfile.ZipFile(path) as archive:
        if sum(entry.file_size for entry in archive.infolist()) > MAX_BYTES:
            raise ValueError('Frame exceeds 256 MiB budget')
    with np.load(path, allow_pickle=False) as data:
        meta = json.loads(str(data['metadata']))
        arrays = {k: data[k] for k in ('velocity', 'pressure', 'density', 'solid', 'boundary_nodes', 'strain_rate', 'wall_velocity') if k in data}
        validate(arrays, meta)
        return arrays, meta

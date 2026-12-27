def read_archive(path: Any, checkpoint: Any = None) -> Tuple[np.ndarray, Dict[str, Any], Dict[str, Any]]:
    if checkpoint is None:
        checkpoint = lambda _n: None
    checkpoint(0)

    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        names = {e.filename for e in entries}
        base = {'metadata.npy', 'populations.npy'}
        if len(entries) != len(names) or names not in (base, base | {'mean_u.npy', 'mean_p.npy', 'mean_rho.npy'}):
            raise ValueError('Native data requires metadata, populations and complete optional means')
        if sum(e.file_size for e in entries) > MAX_BYTES:
            raise ValueError('Native data exceeds 256 MiB expanded budget')

        for entry in entries:
            with archive.open(entry) as stream:
                version = np.lib.format.read_magic(stream)
                if version == (1, 0):
                    shp, _, dt = np.lib.format.read_array_header_1_0(stream)
                elif version == (2, 0):
                    shp, _, dt = np.lib.format.read_array_header_2_0(stream)
                else:
                    raise ValueError('Unsupported native NPY version')
                size = math.prod(shp) * dt.itemsize
                if (dt.hasobject or dt.fields is not None or
                    size + stream.tell() != entry.file_size or
                    (entry.filename == 'metadata.npy' and (shp != () or dt.kind != 'U' or size > MAX_METADATA)) or
                    (entry.filename != 'metadata.npy' and (len(shp) != 4 or dt != np.dtype('float32')))):
                    raise ValueError('Invalid or oversized native NPY header')

        checkpoint(0)

        with archive.open('metadata.npy') as stream:
            meta = json.loads(str(np.load(stream, allow_pickle=False)))
        with archive.open('populations.npy') as stream:
            populations = np.load(stream, allow_pickle=False)
        means = {}
        for name in ('mean_u.npy', 'mean_p.npy', 'mean_rho.npy'):
            if name in names:
                with archive.open(name) as stream:
                    means[name[:-4]] = np.load(stream, allow_pickle=False)

        validate_payload(populations, meta, means)
        checkpoint(0)
        return populations, meta, means

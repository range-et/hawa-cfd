def read(path: Any, expected_hash: Optional[str] = None, allow_wall_zero: bool = False) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError('Boundary file exceeds 64 MiB budget')
    if expected_hash is not None and digest(path) != expected_hash:
        raise ValueError('Boundary file changed; import again')
    with zipfile.ZipFile(path) as z:
        if sum(v.file_size for v in z.infolist()) > MAX_BYTES:
            raise ValueError('Expanded boundary file exceeds 64 MiB')
    with np.load(path, allow_pickle=False) as z:
        meta = json.loads(str(z['metadata']))
        times, velocity = z['times'], z['velocity']
    if meta.get('schema') != SCHEMA:
        raise ValueError('Unsupported boundary schema')
    if not (times.ndim == 1 and 2 <= len(times) <= 1000 and np.isfinite(times).all() and times[0] == 0 and not np.any(np.diff(times) <= 0)):
        raise ValueError('Boundary times must start at zero and strictly increase; 2..1000 frames')
    shape = meta.get('grid', {}).get('shape', [0, 0, 0])
    if not (velocity.shape == (len(times), 3, shape[1], shape[2]) and np.isfinite(velocity).all()):
        raise ValueError('Invalid boundary velocity shape or values')
    quality = meta.get('quality', {})
    if quality.get('transfer_scope') == 'experimental-neutral-nesting':
        raise ValueError('Neutral parent data requires v2 and an explicitly enabled neutral child')
    if not (quality.get('policy') == 'hawa-low-mach-v1' and quality.get('transfer_eligible') and quality.get('status') == 'within-tested-envelope'):
        raise ValueError('Source quality is unchecked or outside the transfer envelope')
    if not allow_wall_zero and np.any(velocity[:, 0] <= 0):
        raise ValueError('Mapped inlet requires positive normal velocity; backflow is unsupported')
    return times.astype(float), velocity.astype(np.float32), meta

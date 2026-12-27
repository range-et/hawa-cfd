def __init__(self, keys: Any, name: str, checkpoint: Any = None) -> None:
    from hawa.fields import display_solid, get, scalar, validity_mask
    if checkpoint is None:
        checkpoint = lambda _n: None
    if not isinstance(keys, list) or not 1 <= len(keys) <= 16 or any(not isinstance(k, str) for k in keys):
        raise ValueError('Use 1..16 immutable field frames')
    self.frames = [get(k) for k in dict.fromkeys(keys)]
    if any(len(a['pressure'].shape) != 3 for a, m in self.frames):
        raise ValueError('Multi-domain views require 3D frames')
    first = self.frames[0][1]
    self.origin, self.basis, self.dx = frame_geometry(first['case'])
    times = [float(m.get('time', 0)) + float(m['case'].get('time_origin_seconds', 0)) for a, m in self.frames]
    if not np.isfinite(times).all() or not np.allclose(times, times[0], rtol=0, atol=1e-8):
        raise ValueError('Field times differ; select frames at the same absolute physical time')
    if len({bool(m.get('mean', False)) for a, m in self.frames}) != 1:
        raise ValueError('Do not mix mean and instantaneous frames')
    if name in ('pressure', 'cp') and len({m['case'].get('reference_pressure', 0.0) for a, m in self.frames}) != 1:
        raise ValueError('Pressure references differ between domains')
    self.rows = []
    self.checkpoint = checkpoint
    self.name = name
    for order, (arrays, meta) in enumerate(self.frames):
        checkpoint(order)
        o, b, dx = frame_geometry(meta['case'])
        if name in ('ux', 'uy', 'uz'):
            idx = ('ux', 'uy', 'uz').index(name)
            values = np.einsum('a,a...->...', b @ self.basis[idx], arrays['velocity'])
        else:
            values = scalar(arrays, name, first['case'] if name == 'cp' else meta['case'])
        self.rows.append(dict(
            order=order, fields=arrays, meta=meta, origin=o, basis=b, dx=dx,
            values=values, invalid=validity_mask(arrays, name),
            shape=np.array(arrays['pressure'].shape),
            display=display_solid(arrays),
            blocked=np.argwhere(validity_mask(arrays, name))
        ))
    self.rows.sort(key=lambda row: (row['dx'], row['order']))
    self.meta = dict(
        first,
        collection=dict(
            domains=len(self.rows),
            absolute_time_seconds=times[0],
            selection='finest containing domain; equal spacing uses input order; no fallback through finer solids',
            frame_ids=list(dict.fromkeys(keys))
        ),
        case=dict(first['case'])
    )

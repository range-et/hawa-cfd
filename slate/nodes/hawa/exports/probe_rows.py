def probe_rows(arrays: Dict[str, Any], meta: Dict[str, Any], points: List[Any]) -> Any:
    import hawa.plugin as _plugin
    origin = np.asarray(meta['origin'])
    basis = np.asarray(meta['basis'])
    dx = meta['dx']
    for start in range(0, len(points), 1024):
        chunk = points[start:start + 1024]
        for offset, value in enumerate(_plugin.sample_arrays(arrays, chunk)):
            point = points[start + offset]
            sampled = point if arrays['pressure'].ndim == 3 else point[:2] + [0.0]
            position = origin + np.asarray(sampled) @ basis * dx
            if not np.isfinite(position).all():
                raise ValueError('Export positions must be finite')
            quantities = [''] * 6 if value is None else value['velocity'] + [value['pressure'], value['density'], value['speed']]
            yield [start + offset] + point + position.tolist() + [int(value is not None)] + quantities

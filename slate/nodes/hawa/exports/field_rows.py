def field_rows(arrays: Dict[str, Any], meta: Dict[str, Any]) -> Any:
    shape = arrays['pressure'].shape
    solid = arrays.get('solid', np.zeros(shape, dtype=bool))
    boundary = arrays.get('boundary_nodes', np.zeros(shape, dtype=bool))
    origin = np.asarray(meta['origin'])
    basis = np.asarray(meta['basis'])
    dx = meta['dx']
    for index in np.ndindex(shape):
        ijk = list(index) + [0] * (3 - len(index))
        position = origin + np.asarray(ijk) @ basis * dx
        if not np.isfinite(position).all():
            raise ValueError('Export positions must be finite')
        valid = not (solid[index] or boundary[index])
        quantities = [''] * 5
        if valid:
            vel = [float(arrays['velocity'][(axis,) + index]) for axis in range(len(shape))]
            vel += [0.0] * (3 - len(shape))
            quantities = vel + [float(arrays['pressure'][index]), float(arrays['density'][index])]
        yield ijk + position.tolist() + [int(solid[index]), int(boundary[index]), int(valid)] + quantities

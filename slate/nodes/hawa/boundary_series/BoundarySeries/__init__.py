def __init__(self, flow: Any, indices: Any = None) -> None:
    ref = flow.spec['boundary_field']
    self.arrays, self.meta = read(ref['path'], ref['sha256'])
    validate_attachment(flow.spec, self.arrays, self.meta)
    self.times = self.arrays['times']
    self.flow = flow
    self.cached = None
    if indices is not None:
        flat = np.ravel_multi_index(self.arrays['indices'].T, flow.resolution)
        self.columns = np.searchsorted(flat, indices)
        if np.any(self.columns >= len(flat)) or not np.array_equal(flat[self.columns], indices):
            raise ValueError('Missing mapped exterior link samples')
    else:
        self.columns = slice(None)

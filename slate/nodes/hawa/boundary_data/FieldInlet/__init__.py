def __init__(self, flow: Any, mask: Any) -> None:
    ref = flow.spec['boundary_field']
    times, velocity, meta = read(ref['path'], ref['sha256'], allow_wall_zero=bool(flow.spec.get('boundary_set')))
    if grid_key(flow.spec) != meta['grid']:
        raise ValueError('Boundary grid mismatch')
    maximum = np.linalg.norm(velocity, axis=1).max() * flow.spec.get('mach', 0.05) / flow.spec['speed']
    if maximum > 0.15:
        raise ValueError('Imported velocity exceeds child lattice Mach 0.15')
    self.times = times
    self.values = velocity
    self.cached = None
    super().__init__(flow.context, flow, mask, velocity[0][:, None])

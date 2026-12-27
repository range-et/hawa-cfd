def __init__(self, solver: Any, plan: Dict[str, Any]) -> None:
    f = self.f = solver.flow
    self.plan = plan
    e = np.asarray(f.stencil.e)
    opposite = np.array([np.flatnonzero(np.all(e == -d, axis=1))[0] for d in e])
    shape = tuple(f.resolution)
    self.faces = [dict(c, density_delta=float(f.units.convert_pressure_to_lu(c.get('pressure_pa', 0.0)) / f.stencil.cs ** 2)) for c in plan['conditions']]
    bq, bi, ix, donor_indices = self._init_link_geometry(f, plan, e, opposite, shape)
    self._init_moment_projections(f, plan, e, shape, bq, bi, ix, donor_indices)
    self.report = dict(plan['report'])

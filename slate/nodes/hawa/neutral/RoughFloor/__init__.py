def __init__(self, solver: Any, z0: Any) -> None:
    import hawa.roughness as _roughness
    f = self.f = solver.flow
    c = f.spec['neutral_precursor']
    self.sample = c.get('wall_sample_index', 0)
    self.factor = f.context.convert_to_tensor(0.41 / np.log1p((self.sample + 0.5) * f.spec['dx'] / _roughness.grid(f.spec)))
    seconds = c.get('wall_filter_seconds', 0.0)
    self.alpha = -math.expm1(-float(f.units.convert_time_to_pu(1)) / seconds) if seconds else 1.0
    self.filtered = None
    self.e = np.asarray(f.stencil.e, dtype=int)
    self.report = {}

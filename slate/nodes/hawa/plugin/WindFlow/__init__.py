def __init__(self, context: Any, spec: Any) -> None:
    self.spec = spec
    shape = spec['shape']
    dx, speed, viscosity = spec['dx'], spec['speed'], spec['viscosity']
    length = dx * (shape[0] - 1)
    units = lt.UnitConversion(
        speed * length / viscosity,
        mach_number=spec.get('mach', 0.05),
        characteristic_length_pu=length,
        characteristic_velocity_pu=speed,
        characteristic_length_lu=shape[0] - 1,
        characteristic_density_pu=spec.get('density', 1.225)
    )
    self.solid = context.zero_tensor(shape, dtype=torch.bool)
    if indices := spec.get('solid', []):
        self.solid.view(-1)[torch.tensor(indices, device=context.device, dtype=torch.long)] = True
    super().__init__(context, shape, units, lt.D3Q19(), lt.QuadraticEquilibrium())

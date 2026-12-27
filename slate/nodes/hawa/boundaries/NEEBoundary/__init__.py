def __init__(self, simulation: Any, plan: Dict[str, Any]) -> None:
    self.sim = simulation
    self.flow = simulation.flow
    self.plan = plan
    f = self.flow
    device = f.context.device
    self.ix = torch.tensor(plan['indices'], device=device, dtype=torch.long)
    self.donor = torch.tensor(plan['donors'], device=device, dtype=torch.long)
    self.owner = plan['owner'].flat[plan['indices']]
    self.velocity, self.select, self.rho = [], [], []
    self.mapped = None
    for face, c in enumerate(plan['conditions']):
        selected = self.owner == face
        self.select.append(torch.tensor(selected, device=device))
        coords = np.array(np.unravel_index(plan['indices'][selected], tuple(f.resolution)))
        axes = [a for a in range(3) if a != face // 2]
        plane = velocity_plane(f.spec, face, c)
        v = plane[:, coords[axes[0]], coords[axes[1]]]
        self.velocity.append(f.units.convert_velocity_to_lu(f.context.convert_to_tensor(v)))
        rho_val = 1.0 + float(f.units.convert_pressure_pu_to_density_lu(c.get('pressure_pa', 0.0))) - float(f.units.convert_pressure_pu_to_density_lu(0.0))
        if not np.isfinite(rho_val) or abs(rho_val - 1.0) > 0.1:
            raise ValueError('Pressure exceeds supported 10% density range')
        self.rho.append(rho_val)
        if c.get('profile') == 'mapped':
            from hawa.boundary_data import FieldInlet
            self.mapped = FieldInlet(f, f.context.zero_tensor(f.resolution, dtype=torch.bool))
            self.mapped_coords = coords[1:]
    self.slip_projections = self._init_slip_projections(plan, f, device)
    self.report = dict(plan['report'])

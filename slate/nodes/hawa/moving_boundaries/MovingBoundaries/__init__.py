def __init__(self, simulation: Any, spec: Dict[str, Any]) -> None:
    self.sim = simulation
    self.flow = simulation.flow
    self.spec = spec
    self.bodies = spec['moving_bodies']
    self.dx = spec['dx']
    self.dt = float(self.flow.units.convert_time_to_pu(1))
    self.tensor = self.flow.context.convert_to_tensor
    self.points = torch.stack(self.flow.grid, -1)
    self.border = torch.zeros_like(self.flow.solid)
    self.border[:2, :, :] = True
    self.border[-2:, :, :] = True
    self.border[:, :2, :] = True
    self.border[:, -2:, :] = True
    self.border[:, :, :2] = True
    self.border[:, :, -2:] = True
    self.static = self.flow.solid.clone()
    self.base_mask = simulation.no_collision_mask.clone()
    self.boundary_index = simulation.collision_index + len(simulation.post_boundaries)
    self.sdfs = {
        b['id']: self.tensor(b['geometry']['values']).reshape(b['geometry']['shape'])
        for b in self.bodies if b['geometry']['type'] == 'sdf'
    }
    self.history = deque(maxlen=10000)
    self.transition_mass = 0.0
    self.poses = []
    self.update(0.0, False)
    simulation._collide_and_stream = self.step

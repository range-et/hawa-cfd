def update(self, time: float, refill: bool = True) -> None:
    flow = self.flow
    old = flow.solid.clone()
    occupied = self.static.clone()
    self.poses = [pose(b, time) for b in self.bodies]
    self.distances = []
    self.masks = []
    for b, state in zip(self.bodies, self.poses):
        sdf = self.distance(b, state)
        mask = sdf <= 0
        if not torch.any(mask):
            raise ValueError('Moving body is unresolved or has left the domain')
        if torch.any(mask & self.border):
            raise ValueError('Moving body needs two-cell clearance from every domain face')
        if torch.any(mask & occupied):
            raise ValueError('Moving bodies overlap another body or stationary geometry')
        occupied |= mask
        self.distances.append(sdf)
        self.masks.append(mask)
    self.impulses = [self.tensor([0.0, 0.0, 0.0]) for _ in self.bodies]
    self.impulse_torques = [x.clone() for x in self.impulses]
    if refill:
        self._refill_and_impulse(old, occupied)
    flow.solid.copy_(occupied)
    self.sim.no_collision_mask.copy_(self.base_mask)
    self.sim.no_collision_mask[occupied] = self.boundary_index
    self.previous_masks = [m.clone() for m in self.masks]

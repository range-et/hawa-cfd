def _refill_and_impulse(self, old: torch.Tensor, occupied: torch.Tensor) -> None:
    flow = self.flow
    emerged = old & ~occupied
    covered = ~old & occupied
    donor = ~old & ~occupied
    rho = flow.rho()
    count = torch.zeros_like(rho, dtype=torch.int32)
    total = torch.zeros_like(flow.f)
    for a in range(3):
        for sign in (-1, 1):
            valid = torch.roll(donor, sign, a)
            count += valid
            total += torch.roll(flow.f, sign, a + 1) * valid
    if bool((emerged & (count[0] == 0)).any().cpu()):
        raise ValueError('No fluid neighbour for newly exposed cell; refine geometry/time step')
    average = total / torch.clamp(count, min=1)
    before_mass = rho[0][~old].sum()
    for i, (mask, state) in enumerate(zip(self.masks, self.poses)):
        was = self.previous_masks[i] if hasattr(self, 'previous_masks') else mask
        removed = covered & mask
        added = emerged & was
        wall = self.velocity(state, self.points) * self.dt / self.dx
        average_rho = average.sum(0, keepdim=True)
        average_u = torch.einsum('qd,q...->d...', flow.torch_stencil.e, average) / torch.clamp(average_rho, min=1e-12)
        refill = flow.equilibrium(flow, average_rho, wall.movedim(-1, 0)) + average - flow.equilibrium(flow, average_rho, average_u)
        average[:, added] = refill[:, added]
        momentum = torch.einsum('qd,q...->...d', flow.torch_stencil.e, flow.f) - rho[0][..., None] * wall
        new_momentum = torch.einsum('qd,q...->...d', flow.torch_stencil.e, average) - average.sum(0)[..., None] * wall
        self.impulses[i] = momentum[removed].sum(0) - new_momentum[added].sum(0)
        arm = (self.points - self.tensor(state['pivot'])) / self.dx
        self.impulse_torques[i] = torch.linalg.cross(arm[removed], momentum[removed], dim=-1).sum(0) - torch.linalg.cross(arm[added], new_momentum[added], dim=-1).sum(0)
    flow.f[:, emerged] = average[:, emerged]
    for mask, state in zip(self.masks, self.poses):
        wall = self.velocity(state, self.points).movedim(-1, 0) * self.dt / self.dx
        solid_eq = flow.equilibrium(flow, rho, wall)
        flow.f[:, mask] = solid_eq[:, mask]
    self.transition_mass += float((flow.rho()[0][~occupied].sum() - before_mass).cpu())

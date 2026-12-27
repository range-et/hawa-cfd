def capture(self) -> None:
    f = self.f
    self.saved = [f.f[:, :, :, 0].clone(), f.f[:, :, :, -1].clone()]
    u = f.units.convert_velocity_to_lu(f.u_pu[:, :, :, self.sample]).clone()
    u[2] = 0.0
    if self.filtered is None:
        self.filtered = u.clone()
    else:
        self.filtered.add_(self.alpha * (u - self.filtered))
    u = self.filtered
    rho = f.rho()[0, :, :, 0]
    self.impulse = -rho[None] * self.factor ** 2 * torch.linalg.vector_norm(u, dim=0)[None] * u

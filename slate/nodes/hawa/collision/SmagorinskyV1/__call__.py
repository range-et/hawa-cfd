def __call__(self, flow: Any) -> torch.Tensor:
    rho = flow.rho()
    eq = flow.equilibrium(flow, rho, flow.u())
    a = flow.shear_tensor(flow.f - eq) / (2 * rho * flow.stencil.cs ** 2)
    mag = torch.sqrt(2 * torch.einsum('ab...,ab...->...', a, a))
    self.tau_eff = 0.5 * (self.tau + torch.sqrt(self.tau ** 2 + 12 * self.constant ** 2 * mag))
    return flow.f - (flow.f - eq) / self.tau_eff

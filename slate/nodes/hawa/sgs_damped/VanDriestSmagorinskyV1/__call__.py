def __call__(self, flow: Any) -> Any:
    rho = flow.rho()
    eq = flow.equilibrium(flow, rho, flow.u())
    a = flow.shear_tensor(flow.f - eq) / (2 * rho * flow.stencil.cs ** 2)
    mag = torch.sqrt(2 * torch.einsum('ab...,ab...->...', a, a))

    if self.wall_distance_np is None:
        cs_eff = self.constant
    else:
        cs2 = float(flow.stencil.cs ** 2)
        nu_lu = (self.tau - 0.5) * cs2
        tau_undamped = damped_smagorinsky_tau(self.tau, mag, self.constant)
        strain_lu = torch.clamp(mag / tau_undamped, min=0.0)
        y_lu = torch.as_tensor(self.wall_distance_np, dtype=flow.f.dtype, device=flow.f.device) / self.dx
        u_tau_lu = torch.sqrt(nu_lu * strain_lu)
        fd = van_driest_factor(y_lu, u_tau_lu, nu_lu, self.a_plus)
        cs_eff = self.constant * fd

    self.tau_eff = damped_smagorinsky_tau(self.tau, mag, cs_eff)
    return flow.f - (flow.f - eq) / self.tau_eff

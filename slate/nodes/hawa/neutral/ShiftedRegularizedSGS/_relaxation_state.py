def _relaxation_state(self, flow: Any) -> Tuple[Any, Any, Any, Any, Any]:
    rho = flow.rho()
    u = flow.u()
    eq = flow.equilibrium(flow, u=u)
    pi = flow.shear_tensor(flow.f - eq)
    magnitude = torch.sqrt(2 * (pi * pi).sum((0, 1))) / (2 * rho[0] * flow.stencil.cs ** 2)
    tau0 = 0.5 + self.margin
    b = 12 * self.cs ** 2 * magnitude
    delta = self.margin + 0.5 * b / (torch.sqrt(tau0 * tau0 + b) + tau0)
    if self.Q is None:
        e = flow.torch_stencil.e
        self.Q = torch.einsum('qa,qb->qab', e, e) - torch.eye(3, device=e.device, dtype=e.dtype)[None] / 3
    neq = torch.einsum('q,qab,ab...->q...', flow.torch_stencil.w, self.Q, pi) * 4.5
    return u, eq, pi, delta, neq

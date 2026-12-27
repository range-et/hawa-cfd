def __call__(self, flow: Any, rho: Any = None, u: Any = None, delta: Any = None) -> torch.Tensor:
    if delta is None:
        delta = flow.f.sum(0, keepdim=True) if rho is None else rho - 1
    rho = 1 + delta
    u = flow.u() if u is None else u
    eu = torch.einsum('qd,d...->q...', flow.torch_stencil.e, u)
    uu = (u * u).sum(0, keepdim=True)
    return torch.einsum('q,q...->q...', flow.torch_stencil.w, delta + rho * (3 * eu + 4.5 * eu * eu - 1.5 * uu))

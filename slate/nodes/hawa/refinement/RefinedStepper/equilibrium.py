@staticmethod
def equilibrium(flow: Any, populations: torch.Tensor) -> torch.Tensor:
    rho = populations.sum(0, keepdim=True)
    u = torch.einsum('qd,q...->d...', flow.torch_stencil.e, populations) / rho
    return flow.equilibrium(flow, rho, u)

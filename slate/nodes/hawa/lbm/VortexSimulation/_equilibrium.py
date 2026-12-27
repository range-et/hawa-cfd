def _equilibrium(self, rho: torch.Tensor, u: torch.Tensor) -> torch.Tensor:
    cu = self.c[:, 0, None, None] * u[0] + self.c[:, 1, None, None] * u[1]
    uu = (u * u).sum(dim=0)
    return self.w * rho * (1.0 + 3.0 * cu + 4.5 * cu * cu - 1.5 * uu)

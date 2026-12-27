def fields(self) -> Tuple[torch.Tensor, torch.Tensor]:
    rho = self.f.sum(dim=0)
    momentum = (self.f[:, None] * self.c[:, :, None, None]).sum(dim=0)
    u = momentum / rho[None]
    return rho, u

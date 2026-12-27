def composite_mass(self) -> torch.Tensor:
    c = self.coarse.flow
    f = self.fine.flow

    def integral(rho):
        for axis in range(rho.ndim):
            weight = torch.ones(rho.shape[axis], device=rho.device, dtype=rho.dtype)
            weight[0] = weight[-1] = 0.5
            shape = [1] * rho.ndim
            shape[axis] = -1
            rho = rho * weight.reshape(shape)
        return rho.sum()

    region = tuple(slice(a, b + 1) for a, b in zip(self.lower, self.upper))
    coarse_total = c.rho().sum()
    coarse_interior = integral(c.rho()[0][region])
    fine_total = integral(f.rho()[0]) / (2 ** self.d)
    return coarse_total - coarse_interior + fine_total

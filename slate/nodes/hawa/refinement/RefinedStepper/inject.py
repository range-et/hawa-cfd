def inject(self, coarse: torch.Tensor) -> None:
    f = self.fine.flow
    value = self.interpolate(coarse)
    eq = self.equilibrium(f, value)
    value = eq + self.scale * (value - eq)
    f.f[:, self.boundary] = value[:, self.boundary]

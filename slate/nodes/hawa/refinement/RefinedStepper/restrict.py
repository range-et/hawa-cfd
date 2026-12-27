def restrict(self) -> None:
    f = self.fine.flow
    c = self.coarse.flow
    eq = self.equilibrium(f, f.f)
    neq = f.f - eq
    filtered = sum(torch.roll(neq, tuple(int(x) for x in e), tuple(range(1, self.d + 1))) for e in f.stencil.e) / f.stencil.q
    c.f[self.c_slice] = (eq + filtered / self.scale)[self.f_slice]

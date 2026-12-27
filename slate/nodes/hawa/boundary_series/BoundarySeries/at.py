def at(self, time: Any) -> Tuple[Any, Any]:
    if not np.isfinite(time) or time < -1e-10 or time > self.times[-1] + 1e-10:
        raise ValueError('Boundary time coverage exhausted')
    i = max(0, min(int(np.searchsorted(self.times, time, side='right')) - 1, len(self.times) - 2))
    if self.cached != i:
        self.v = [self.flow.context.convert_to_tensor(self.arrays['velocity'][j][:, self.columns]) for j in (i, i + 1)]
        self.p = [self.flow.context.convert_to_tensor(self.arrays['pressure'][j][self.columns]) for j in (i, i + 1)]
        self.cached = i
        self.strain = [self.flow.context.convert_to_tensor(self.arrays['strain_rate'][j][:, :, self.columns]) for j in (i, i + 1)] if 'strain_rate' in self.arrays else None
    w = (time - self.times[i]) / (self.times[i + 1] - self.times[i])
    return self.v[0] * (1.0 - w) + self.v[1] * w, self.p[0] * (1.0 - w) + self.p[1] * w

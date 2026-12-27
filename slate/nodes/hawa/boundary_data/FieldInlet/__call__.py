def __call__(self, flow: Any) -> Any:
    t = flow.units.convert_time_to_pu(flow.i + 1)
    if t > self.times[-1] + 1e-10:
        raise ValueError('Boundary time coverage exhausted; capture a longer parent recording')
    i = max(0, min(int(np.searchsorted(self.times, t, side='right')) - 1, len(self.times) - 2))
    if self.cached != i:
        self.a = flow.context.convert_to_tensor(self.values[i][:, None])
        self.b = flow.context.convert_to_tensor(self.values[i + 1][:, None])
        self.cached = i
    w = (t - self.times[i]) / (self.times[i + 1] - self.times[i])
    self.velocity = self.a * (1.0 - w) + self.b * w
    return super().__call__(flow)

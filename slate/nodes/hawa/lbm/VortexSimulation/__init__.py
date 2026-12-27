def __init__(self, backend: Backend, config: Optional[VortexConfig] = None) -> None:
    self.backend = backend
    self.config = config if config is not None else VortexConfig()
    self.iteration = 0
    self.elapsed_seconds = 0.0
    self.dtype = torch.float32
    kwargs = {'device': backend.device, 'dtype': self.dtype}
    self.c = torch.tensor(VELOCITIES, **kwargs)
    self.w = torch.tensor(WEIGHTS, **kwargs)[:, None, None]
    n = self.config.size
    axis = torch.arange(n, **kwargs) * (2 * math.pi / n)
    y, x = torch.meshgrid(axis, axis, indexing='ij')
    self.initial_u = torch.stack((
        self.config.speed * torch.sin(x) * torch.cos(y),
        -self.config.speed * torch.cos(x) * torch.sin(y)
    ))
    rho = 1.0 + 0.75 * self.config.speed ** 2 * (torch.cos(2 * x) + torch.cos(2 * y))
    self.f = self._equilibrium(rho, self.initial_u)
    self._next = torch.empty_like(self.f)
    self.initial_mass = float(self.f.sum().cpu())

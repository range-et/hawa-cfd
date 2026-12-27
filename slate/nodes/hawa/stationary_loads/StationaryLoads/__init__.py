def __init__(self, flow: Any, spec: Any, body_indices: Any, bodies: Any, origin_world_m: Any = (0.0, 0.0, 0.0), basis: Any = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)), capacity: Any = 100000) -> None:
    device = str(flow.context.device)
    owner = validate_case(spec, body_indices, device)
    if getattr(flow, 'spec', None) != spec:
        raise ValueError('Collector case must match actual flow specification')
    if not (flow.stencil.q == 19 and flow.stencil.d == 3 and tuple(flow.resolution) == tuple(spec['shape'])):
        raise ValueError('Collector requires matching D3Q19 flow')
    if flow.f.dtype not in (torch.float32, torch.float64):
        raise ValueError('Collector supports CPU float32 or float64')
    if not (isinstance(bodies, list) and 1 <= len(bodies) <= 4):
        raise ValueError('Provide body moment references')
    parsed = [check(Body, b, 'Body') for b in bodies]
    if [b.body_id for b in parsed] != list(body_indices):
        raise ValueError('Body reference order must match ownership IDs')
    if not (type(capacity) is int and 1 <= capacity <= 100000):
        raise ValueError('History capacity must be 1..100000')
    origin, transform = world_basis(origin_world_m, basis)
    mask = torch.as_tensor(owner > 0, dtype=torch.bool, device='cpu')
    if not torch.equal(mask, flow.solid):
        raise ValueError('Flow solid mask differs from declared ownership')
    super().__init__(mask)
    self.flow = flow
    self.capacity = capacity
    self.history = deque()
    self.dtype = str(flow.f.dtype)
    self.dx = float(spec['dx'])
    self.dt = float(flow.units.convert_time_to_pu(1))
    rho_pu = float(flow.units.characteristic_density_pu)
    rho_lu = float(flow.units.characteristic_density_lu)
    actual_dx = float(flow.units.convert_length_to_pu(1))
    if not all(math.isfinite(v) and v > 0 for v in (self.dt, rho_pu, rho_lu, actual_dx)):
        raise ValueError('Force conversion scales must be positive finite')
    if not (math.isclose(actual_dx, self.dx, rel_tol=1e-12) and math.isclose(rho_pu, spec['density'], rel_tol=1e-12)):
        raise ValueError('Flow units differ from declared physical case')
    try:
        self.scale = rho_pu / rho_lu * self.dx**4 / self.dt**2
    except (OverflowError, ZeroDivisionError):
        raise ValueError('Force conversion overflow or underflow')
    if not (math.isfinite(self.scale) and self.scale > 0):
        raise ValueError('Force conversion scale must be positive finite')
    self.links = self._build_links(flow, owner, parsed, origin, transform)

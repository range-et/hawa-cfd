def __init__(self, coarse: Any, fine: Any, lower: Any, upper: Any) -> None:
    _validate_patch_bounds(coarse.flow.resolution, fine.flow.resolution, lower, upper)
    self.coarse = coarse
    self.fine = fine
    self.lower = tuple(lower)
    self.upper = tuple(upper)
    c = coarse.flow
    f = fine.flow
    self.d = c.stencil.d
    if c.stencil.q != f.stencil.q:
        raise ValueError('Matching stencils required')
    if type(coarse.collision).__name__ != 'BGKCollision' or type(fine.collision).__name__ != 'BGKCollision':
        raise ValueError('Refinement currently supports BGK only')
    tc = float(coarse.collision.tau)
    tf = float(fine.collision.tau)
    if abs(tf - (2 * tc - 0.5)) > 1e-6:
        raise ValueError('Fine relaxation must equal 2*tau_coarse - 0.5')
    self.scale = tf / (2 * tc)
    self.maps = []
    for a, b in zip(lower, upper):
        x = np.arange(2 * (b - a) + 1) / 2 + a
        k = np.floor(x).astype(int)
        t = x - k
        weights = np.stack((
            -t * (t - 1) * (t - 2) / 6,
            (t + 1) * (t - 1) * (t - 2) / 2,
            -(t + 1) * t * (t - 2) / 2,
            (t + 1) * t * (t - 1) / 6
        ))
        self.maps.append((
            torch.tensor(k[None, :] + np.arange(-1, 3)[:, None], device=c.context.device, dtype=torch.long),
            c.context.convert_to_tensor(weights)
        ))
    mask = np.zeros(f.resolution, dtype=bool)
    for axis in range(self.d):
        mask[(slice(None),) * axis + (0,)] = True
        mask[(slice(None),) * axis + (-1,)] = True
    self.boundary = torch.tensor(mask, device=f.context.device)
    if hasattr(f, 'solid') and bool(f.solid[self.boundary].any().cpu()):
        raise ValueError('Refinement interface must stay in fluid')
    self.c_slice = (slice(None),) + tuple(slice(a + 1, b) for a, b in zip(lower, upper))
    self.f_slice = (slice(None),) + tuple(slice(2, -2, 2) for _ in lower)

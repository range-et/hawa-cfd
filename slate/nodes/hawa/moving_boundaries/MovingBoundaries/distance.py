def distance(self, body: Dict[str, Any], state: Dict[str, Any]) -> torch.Tensor:
    g = body['geometry']
    if g['type'] == 'sphere':
        center = _rotate(self.tensor(g['center']) - self.tensor(body['pivot']), self.tensor(state['rotation']).T) + self.tensor(state['pivot'])
        return _radial_distance(self.points - center, g['radius'])
    
    p = _rotate(self.points - self.tensor(state['pivot']), self.tensor(state['rotation'])) + self.tensor(body['pivot'])
    
    if g['type'] == 'cylinder':
        p = p - self.tensor(g['center'])
        a = _radial_distance(p[..., :2], g['radius'])
        b = torch.abs(p[..., 2]) - g['length'] / 2.0
        return torch.sqrt(torch.clamp(a, min=0) ** 2 + torch.clamp(b, min=0) ** 2) + torch.minimum(torch.maximum(a, b), torch.zeros_like(a))
    
    elif g['type'] == 'sdf':
        x = (p - self.tensor(g['origin'])) / g['spacing']
        grid = self.sdfs[body['id']]
        n_t = torch.tensor(g['shape'], device=x.device)
        lo = torch.floor(x).long()
        lo = torch.maximum(torch.minimum(lo, n_t - 2), torch.zeros_like(lo))
        f = x - lo
        valid = ((x >= 0.0) & (x <= n_t - 1)).all(-1)
        
        value = torch.zeros_like(x[..., 0])
        for i, (di, dj, dk) in enumerate(itertools.product((0, 1), repeat=3)):
            idx = (lo[..., 0] + di, lo[..., 1] + dj, lo[..., 2] + dk)
            w = ((1 - f[..., 0]) if di == 0 else f[..., 0]) * \
                ((1 - f[..., 1]) if dj == 0 else f[..., 1]) * \
                ((1 - f[..., 2]) if dk == 0 else f[..., 2])
            value = value + w * grid[idx]
        
        return torch.where(valid, value, torch.full_like(value, 2.0 * self.dx))
    
    raise ValueError(f"Unsupported geometry type: {g['type']}")

def __call__(self, flow: Any) -> Any:
    if flow is not self.flow:
        raise ValueError('Collector belongs to a different flow')
    if len(self.history) >= self.capacity:
        raise ValueError('Measurement history capacity exhausted; no samples discarded')
    loads = []
    for body_id, links in self.links:
        force = torch.zeros(3, dtype=torch.float64, device='cpu')
        torque = torch.zeros(3, dtype=torch.float64, device='cpu')
        for direction, mask, arm, vector in links:
            transfer = (2 * flow.f[direction][mask]).to(torch.float64)[:, None] * vector
            force += transfer.sum(0)
            torque += torch.linalg.cross(arm, transfer, dim=-1).sum(0)
        force *= self.scale
        torque *= self.scale
        if not bool(torch.isfinite(force).all()) or not bool(torch.isfinite(torque).all()):
            raise ValueError('Nonfinite population-derived loads')
        loads.append(dict(body_id=body_id, force_world_n=force.tolist(), torque_world_nm=torque.tolist()))
    self.history.append(dict(
        source_step=int(flow.i),
        source_time_s=float(flow.i * self.dt),
        loads=loads,
        solver_dtype=self.dtype,
        reduction_dtype='float64',
        method='full-way momentum exchange; pre-stream source state'
    ))
    return super().__call__(flow)

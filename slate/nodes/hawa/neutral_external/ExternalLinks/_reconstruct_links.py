def _reconstruct_links(self, f: Any, out: torch.Tensor, mapped_pressure: Any) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
    out[self.body_q, self.body_ix] = self.saved[self.body_opposite, self.body_ix]
    source = self.saved[:, self.donor].clone()
    delta = source.sum(0, keepdim=True)
    rho = 1 + delta
    u = torch.einsum('qd,qn->dn', f.torch_stencil.e, source) / rho
    follow = []
    for face, condition, mask in self.active_faces:
        if condition['type'] != 'open':
            continue
        normal = u[face // 2] * (1 if face % 2 else -1)
        parent_normal = self.velocity[face // 2] * (1 if face % 2 else -1) if self.mapped is not None else normal
        outgoing = mask & (parent_normal >= 0)
        speed = normal[outgoing].clamp(0, 1)
        source[:, outgoing] = (self.saved[:, self.ix[outgoing]] + speed[None] * source[:, outgoing]) / (1 + speed[None])
        if condition.get('backflow_mode') == 'pressure' and self.mapped is None:
            follow.append((face // 2, mask))
    snapshot_normal = u.clone()
    delta = source.sum(0, keepdim=True)
    rho = 1 + delta
    u = torch.einsum('qd,qn->dn', f.torch_stencil.e, source) / rho
    if follow:
        current = out[:, self.donor]
        current = torch.einsum('qd,qn->dn', f.torch_stencil.e, current) / (1 + current.sum(0))
        current = torch.where(self.donor_complete[None], current, snapshot_normal)
        for axis, mask in follow:
            u[axis, mask] = current[axis, mask]
    target_u = u.clone()
    target_delta = delta.clone()
    incoming = f.context.zero_tensor([])
    for face, condition, mask in self.active_faces:
        if condition['type'] == 'velocity':
            target_u[:, mask] = self.velocity[:, mask]
        elif condition['type'] == 'open':
            incoming_velocity = self.velocity if self.mapped is not None else u
            inward = incoming_velocity[face // 2, mask] * (1 if face % 2 else -1) < 0
            incoming += inward.sum()
            target_u[:, mask] = torch.where(inward[None], self.velocity[:, mask], u[:, mask])
            target_delta[:, mask] = torch.where(inward[None], delta[:, mask],
                mapped_pressure[None, mask] if mapped_pressure is not None else torch.full_like(delta[:, mask], condition['density_delta']))
            if self.mapped is None and condition.get('backflow_mode', 'velocity') == 'pressure':
                target_u[face // 2, mask] = u[face // 2, mask]
                target_delta[:, mask] = condition['density_delta']
    reconstructed = source + f.equilibrium(f, u=target_u, delta=target_delta) - f.equilibrium(f, u=u, delta=delta)
    out[self.q, self.ix] = reconstructed[self.q, self.column]
    exchange = (out[self.q, self.ix] - self.saved[self.opposite, self.ix]).sum()
    return target_u, target_delta, incoming, exchange

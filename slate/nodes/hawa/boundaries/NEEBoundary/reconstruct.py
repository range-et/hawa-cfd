def reconstruct(self) -> None:
    f = self.flow
    source = f.f.reshape(f.stencil.q, -1)[:, self.donor].clone()
    rho = source.sum(0, keepdim=True)
    u = torch.einsum('qd,qn->dn', f.torch_stencil.e, source) / rho
    neq = source - f.equilibrium(f, rho, u)
    mass = neq.sum(0)
    momentum = torch.einsum('qd,qn->dn', f.torch_stencil.e, neq)
    neq -= f.torch_stencil.w[:, None] * (mass[None] + torch.einsum('qd,dn->qn', f.torch_stencil.e, momentum) / f.stencil.cs ** 2)
    target_rho, target_u, reversed_nodes = self._compute_targets(f, rho, u)
    for axis, mask, reflection in self.slip_projections:
        target_u[axis, mask] = 0
        neq[:, mask] = 0.5 * (neq[:, mask] + neq[reflection][:, mask])
    values = f.equilibrium(f, target_rho, target_u) + neq
    drho = target_rho[0] - values.sum(0)
    dm = target_rho * target_u - torch.einsum('qd,qn->dn', f.torch_stencil.e, values)
    values += f.torch_stencil.w[:, None] * (drho[None] + torch.einsum('qd,dn->qn', f.torch_stencil.e, dm) / f.stencil.cs ** 2)
    delta = (values - f.f.reshape(f.stencil.q, -1)[:, self.ix]).sum()
    f.f.reshape(f.stencil.q, -1)[:, self.ix] = values
    self.report.update(
        reconstruction_mass_lu=float(delta.cpu()),
        open_incoming_nodes=reversed_nodes,
        conservation_claim=False,
        method_note='full-node NEE; open sign switch is approximate and may reflect disturbances'
    )

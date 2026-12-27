def _regularize_exterior(self, f: Any, out: torch.Tensor, target_u: torch.Tensor, target_delta: torch.Tensor, mapped_pressure: Any) -> torch.Tensor:
    ni, columns = self.fd_nodes, self.fd_columns
    before = out[:, ni].sum()
    if self.mapped is not None:
        target_u = self.velocity
        target_delta = mapped_pressure[None]
        mapped_strain = self.mapped.strain_at(float(f.units.convert_time_to_pu(f.i + 1)))
    else:
        mapped_strain = None

    if mapped_strain is not None:
        strain = mapped_strain[:, :, columns] * float(f.units.convert_time_to_pu(1))
    else:
        velocity = f.u().reshape(3, -1)
        velocity[:, ni] = target_u[:, columns]
        velocity = velocity.reshape(3, *f.resolution)
        gradient = torch.stack([torch.stack(torch.gradient(velocity[i], dim=(0, 1, 2), edge_order=2)) for i in range(3)]).reshape(3, 3, -1)[:, :, ni]
        strain = 0.5 * (gradient + gradient.transpose(0, 1))

    c = f.spec['neutral_precursor']
    tau = f.units.relaxation_parameter_lu + 3 * c.get('smagorinsky_constant', 0.17) ** 2 * torch.sqrt(2 * (strain * strain).sum((0, 1)))
    d = target_delta[:, columns]
    pi = -(2 / 3) * (1 + d) * tau * strain
    neq = 4.5 * torch.einsum('q,qab,abn->qn', f.torch_stencil.w, self.Q, pi)
    regularized = f.equilibrium(f, u=target_u[:, columns], delta=d) + neq
    candidate = torch.where(self.protected, out[:, ni], regularized)
    moments = torch.cat((d, (1 + d) * target_u[:, columns]), dim=0)
    residual = moments - self.moments @ candidate
    candidate = candidate + torch.einsum('nqk,kn->qn', self.projection, residual)
    stress_residual = self.second_moments @ (regularized - candidate)
    out[:, ni] = candidate + torch.einsum('nqk,kn->qn', self.stress_projection, stress_residual)

    for _ in range(2):
        out[0, ni] += d[0] - out[:, ni].sum(0)
    return out[:, ni].sum() - before

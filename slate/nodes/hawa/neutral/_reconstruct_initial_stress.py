def _reconstruct_initial_stress(f: Any, model: Any, imported: Dict[str, Any]) -> None:
    pressure = f.context.convert_to_tensor(imported['initial_pressure'][None])
    velocity = f.units.convert_velocity_to_lu(f.context.convert_to_tensor(imported['initial_velocity']))
    feq = f.equilibrium(f, u=velocity, delta=f.units.convert_pressure_to_lu(pressure) / f.stencil.cs ** 2)
    f.f = feq
    if 'initial_strain_rate' in imported:
        strain = f.context.convert_to_tensor(imported['initial_strain_rate']) * float(f.units.convert_time_to_pu(1))
    else:
        u = f.u()
        gradient = torch.stack([torch.stack(torch.gradient(u[i], dim=(0, 1, 2), edge_order=2)) for i in range(3)])
        strain = (gradient + gradient.transpose(0, 1)) * 0.5
    magnitude = torch.sqrt(2 * (strain * strain).sum((0, 1)))
    tau = 0.5 + model.margin + 3 * model.cs ** 2 * magnitude
    pi = -(2 / 3) * f.rho() * tau * strain
    e = f.torch_stencil.e
    Q = torch.einsum('qa,qb->qab', e, e) - torch.eye(3, device=e.device, dtype=e.dtype)[None] / 3
    f.f += 4.5 * torch.einsum('q,qab,ab...->q...', f.torch_stencil.w, Q, pi)
    f.f[:, f.solid] = 0

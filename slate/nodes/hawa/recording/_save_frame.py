def _save_frame(session: Any, root: Path, case: Dict[str, Any], frame_index: int, saved_bytes: int, checkpoint: Any) -> Tuple[int, Dict[str, Any]]:
    checkpoint(session.flow.i)
    meta = {
        'iteration': session.flow.i,
        'time': session.flow.units.convert_time_to_pu(session.flow.i),
        'case': case,
        'mean': False,
        'samples': 0,
        'quality': dict(session.quality)
    }
    if hasattr(session.solver, 'moving'):
        meta['motion'] = session.solver.moving.metadata()
    name = f'frame-{frame_index:06d}.npz'
    fields = session.fields()
    if session.spec.get('neutral_precursor'):
        import torch
        flow = session.flow
        model = session.solver.collision
        rho = flow.rho()
        pi = flow.shear_tensor(flow.f - flow.equilibrium(flow))
        magnitude = torch.sqrt(2.0 * (pi * pi).sum((0, 1))) / (2.0 * rho[0] * flow.stencil.cs ** 2)
        tau0 = 0.5 + model.margin
        b = 12.0 * model.cs ** 2 * magnitude
        tau = tau0 + 0.5 * b / (torch.sqrt(tau0 * tau0 + b) + tau0)
        strain = -pi / (2.0 * rho * flow.stencil.cs ** 2 * tau * float(flow.units.convert_time_to_pu(1)))
        strain[:, :, flow.solid] = 0.0
        fields['strain_rate'] = strain.detach().cpu().numpy().copy()
        wall = session.solver.rough_floor
        if wall.filtered is not None:
            fields['wall_velocity'] = flow.units.convert_velocity_to_pu(wall.filtered).detach().cpu().numpy().copy()
    metadata = np.array(json.dumps(meta))
    size = sum(v.nbytes for v in fields.values()) + metadata.nbytes
    if saved_bytes + size > 2 * 1024 ** 3:
        raise ValueError('Recording exceeds 2 GiB uncompressed budget')
    with (root / name).open('wb') as f:
        np.savez_compressed(f, **fields, metadata=metadata)
    return saved_bytes + size, {'file': name, 'time': meta['time'], 'iteration': meta['iteration']}

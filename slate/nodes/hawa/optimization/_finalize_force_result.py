def _finalize_force_result(history: Any, session: Any, steps: int, window: int, reference_volume: float, mask: torch.Tensor) -> Dict[str, Any]:
    units = session.flow.units
    dx = float(session.spec['dx'])
    dt = units.convert_time_to_pu(1)
    scale = units.characteristic_density_pu / units.characteristic_density_lu * dx**4 / dt**2
    
    forces = torch.stack(list(history)).cpu().numpy().astype(float) * scale
    mean = forces.mean(axis=0)
    
    denominator = 0.5 * session.spec.get('density', 1.225) * session.spec['speed']**2 * reference_volume**(2/3)
    fitness = float(mean[0] / denominator)
    
    if not math.isfinite(fitness) or fitness <= 0.0:
        raise RuntimeError('Nonpositive or nonfinite resistance; revise the evaluation duration or case')
    
    return {
        'fitness': fitness,
        'force_newtons': mean.tolist(),
        'force_std_newtons': forces.std(axis=0).tolist(),
        'samples': len(forces),
        'steps': steps,
        'window': window,
        'reference_volume': reference_volume,
        'voxel_volume': int(mask.sum().cpu()) * dx**3,
        'metric': 'mean X momentum exchange / (0.5 rho U^2 V_ref^(2/3))',
        'limits': 'Fixed-duration, single-phase submerged-body demonstration. No free surface or wave resistance.'
    }

def run_hawa_cavity(hawa_config: Dict[str, Any], bundle: Dict[str, Any], device: str = 'cpu', dtype: str = 'float64', target_time_s: float = 3.5) -> Dict[str, Any]:
    import lettuce as lt
    import torch
    import hawa.backends as _backends

    validate_bundle(bundle)
    backend = _backends.select_backend(device)
    torch_dtype = torch.float64 if dtype == 'float64' else torch.float32
    if backend.device.type == 'mps':
        torch_dtype = torch.float32

    ctx = lt.Context(backend.device, torch_dtype, use_native=False)
    n = int(hawa_config['resolution'])
    flow = lt.Cavity2D(ctx, resolution=n, reynolds_number=float(hawa_config['reynolds_number']), mach_number=float(hawa_config['mach_number']))
    sim = lt.Simulation(flow=flow, collision=lt.BGKCollision(flow.units.relaxation_parameter_lu), reporter=[])
    dt = float(flow.units.convert_time_to_pu(1))
    steps = max(1, int(round(float(target_time_s) / dt)))
    sim(steps)
    backend.synchronize()

    u = flow.u_pu.detach().cpu().numpy()
    p = flow.p_pu[0].detach().cpu().numpy()
    if not np.isfinite(u).all() or not np.isfinite(p).all():
        raise RuntimeError('Hawa Cavity2D produced non-finite fields')

    axis = np.arange(n, dtype=float) / float(n)
    probes, pairs = _sample_hawa_bundle(bundle, u, p, [axis, axis])

    return dict(
        device=backend.info()['selected'],
        dtype=str(torch_dtype),
        steps=steps,
        physical_time_s=float(flow.units.convert_time_to_pu(steps)),
        tau=float(flow.units.relaxation_parameter_lu),
        resolution=n,
        mach_number=float(hawa_config['mach_number']),
        probes=probes,
        pressure_pairs=pairs
    )

def run_hawa_channel(spec: Dict[str, Any], bundle: Dict[str, Any], device: str = 'cpu', max_steps: int = 16000, check_interval: int = 1000, settle_tol: float = 1e-3) -> Dict[str, Any]:
    validate_bundle(bundle)
    import hawa.plugin as _plugin
    session = _plugin.Session(spec, device=device)
    dx = float(spec['dx'])
    axes = [np.arange(n, dtype=float) * dx for n in spec['shape']]
    u_scale = float(bundle['reference_speed_m_s'])
    p_scale = max(0.5 * float(bundle['density_kg_m3']) * u_scale * u_scale, 1e-12)
    prev_probes = prev_pairs = None
    settled = False
    drift = float('inf')
    cur_probes = {}
    cur_pairs = {}
    while session.flow.i < max_steps:
        chunk = min(check_interval, max_steps - session.flow.i)
        session.advance(chunk)
        fields = session.fields()
        cur_probes, cur_pairs = _sample_hawa_bundle(bundle, fields['velocity'], fields['pressure'], axes, solid=fields.get('solid'))
        if prev_probes is not None:
            drift = _max_observable_drift(prev_probes, cur_probes, prev_pairs, cur_pairs, u_scale, p_scale)
            if drift <= settle_tol:
                settled = True
                break
        prev_probes, prev_pairs = cur_probes, cur_pairs
    return {
        'device': session.backend.info()['selected'],
        'dtype': str(session.flow.context.dtype),
        'steps': int(session.flow.i),
        'physical_time_s': float(session.flow.units.convert_time_to_pu(session.flow.i)),
        'tau': float(session.flow.units.relaxation_parameter_lu),
        'settled': settled,
        'final_drift': drift,
        'relative_mass_change': float(session.relative_mass_change),
        'probes': cur_probes,
        'pressure_pairs': cur_pairs
    }

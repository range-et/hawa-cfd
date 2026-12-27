def _prepare_window(value: Dict[str, Any], req: Any, spec: Dict[str, Any]) -> None:
    from hawa.measurements import Probe, sample_probes
    steps = value['steps']
    if not isinstance(steps, int) or not (4 <= steps <= 100000):
        raise ValueError('Sweep steps must be an integer from 4 to 100000')
    probes = value['probes']
    if not isinstance(probes, list) or len(probes) > 256 or steps * len(probes) > 100000:
        raise ValueError('Probe capture exceeds the bounded 100000-row budget')
    for probe in probes:
        Probe.model_validate(probe)
    if probes:
        sample_probes(req, probes, 0.0, lambda point: None)
    speed = spec.get('speed', 0.0)
    if speed == 0.0:
        raise ValueError('Candidate physical timestep must be finite and positive')
    dt = spec.get('mach', 0.05) * spec['dx'] / (math.sqrt(3) * speed)
    if not math.isfinite(dt) or dt <= 0:
        raise ValueError('Candidate physical timestep must be finite and positive')
    endpoints = [req.window.start_s / dt, req.window.end_s / dt]
    if not np.isfinite(endpoints).all():
        raise ValueError('Measurement window must cover enough exact source steps within the run')
    if any(not math.isclose(x, round(x), rel_tol=1e-9, abs_tol=1e-12) for x in endpoints):
        raise ValueError('Measurement window must cover enough exact source steps within the run')
    if endpoints[1] > steps - 1 + 1e-9:
        raise ValueError('Measurement window must cover enough exact source steps within the run')
    if round(endpoints[1]) - round(endpoints[0]) + 1 < req.window.minimum_samples:
        raise ValueError('Measurement window must cover enough exact source steps within the run')

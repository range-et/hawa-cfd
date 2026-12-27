def sample_probes(request: Any, probes: Any, time_s: Any, sampler: Any) -> List[Dict[str, Any]]:
    req = validate_request(request)
    if type(time_s) not in (int, float) or not np.isfinite(time_s) or time_s < 0:
        raise ValueError('Probe time must be finite nonnegative seconds')
    if not isinstance(probes, list) or not 1 <= len(probes) <= 256:
        raise ValueError('Provide 1..256 probes')
    parsed = [check(Probe, probe, 'Probe') for probe in probes]
    if len({p.probe_id for p in parsed}) != len(parsed):
        raise ValueError('Probe IDs must be unique')
    ids = {b.body_id for b in req.bodies}
    if any(p.body_id is not None and p.body_id not in ids for p in parsed):
        raise ValueError('Unknown probe body')
    q = 0.5 * req.references.density_kg_m3 * req.references.speed_m_s * req.references.speed_m_s
    results = []
    for probe in parsed:
        pressure = sampler(list(probe.position_world_m))
        if pressure is not None and (type(pressure) not in (int, float) or not np.isfinite(pressure)):
            raise ValueError('Sampler must return finite pressure Pa or None')
        results.append(dict(
            schema=SCHEMA,
            identity=req.identity.model_dump(),
            time_s=float(time_s),
            **probe.model_dump(),
            valid=pressure is not None,
            reason='' if pressure is not None else 'sample invalid or outside fluid',
            pressure_pa=pressure,
            Cp=None if pressure is None else (pressure - req.references.pressure_pa) / q,
            approximate_surface=probe.body_id is not None
        ))
    return finite_result(results)

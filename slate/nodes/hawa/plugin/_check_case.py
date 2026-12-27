def _check_case(spec: Any) -> Dict[str, Any]:
    import math
    origin_time = spec.get('time_origin_seconds', 0.0)
    if not isinstance(origin_time, (int, float)) or not math.isfinite(origin_time) or origin_time < 0:
        raise ValueError('Case time origin must be finite nonnegative seconds')
    if 'example' in spec:
        return _check_example_case(spec)
    shape = spec['shape']
    if len(shape) != 3 or any(type(n) is not int or n < 4 for n in shape):
        raise ValueError('A 3D domain requires three integer resolutions >= 4')
    if math.prod(shape) > 2_000_000:
        raise ValueError('This release limits dense grids to two million cells')
    dx, speed, viscosity, density, mach = [float(spec.get(k, d)) for k, d in (('dx', 0), ('speed', 1), ('viscosity', 1.5e-5), ('density', 1.225), ('mach', 0.05))]
    if any(not math.isfinite(x) or x <= 0 for x in (dx, speed, viscosity, density, mach)):
        raise ValueError('Cell size, inlet speed, viscosity, density and Mach must be finite and positive')
    if mach > 0.15:
        raise ValueError('Use lattice Mach <= 0.15 for this low-Mach solver')
    from hawa.atmosphere import scaling_report
    scaling = scaling_report(dx, speed, viscosity, mach)
    tau = scaling['tau']
    neutral = 'neutral_precursor' in spec
    if neutral:
        import hawa.neutral as _neutral
        _neutral.validate(spec)
    if tau <= 0.500001 and not neutral:
        raise ValueError('Physical viscosity/resolution puts FP32 relaxation too close to 0.5 (tau-0.5={:.6g}, FP32={:.6g}); no qualified coarse-grid atmospheric model is available. Do not increase molecular viscosity to claim real-air results'.format(scaling['tau_minus_half'], scaling['tau_minus_half_fp32']))
    general = _check_case_boundaries(spec, shape, speed, mach, neutral)
    from hawa.admission import estimate_case_budget
    budget = estimate_case_budget(spec)
    boundary_report = None
    if neutral and spec.get('neutral_precursor', {}).get('mode') == 'external':
        from hawa.neutral_external import compile_links
        boundary_report = compile_links(spec)['report']
    elif general and not neutral:
        from hawa.boundaries import compile_plan
        boundary_report = compile_plan(spec)['report']
    elif spec.get('boundary_method') and not neutral:
        raise ValueError('Explicit boundary method requires a boundary set')
    return {
        'valid': True,
        'case_hash': case_key(spec),
        'shape': shape,
        'tau': tau,
        'reynolds': speed * dx * max(shape) / viscosity,
        **budget,
        'time_step_seconds': mach / math.sqrt(3) * dx / speed,
        'boundary_plan': boundary_report,
        'numerical_scaling': scaling,
        'neutral_model': _neutral.validate(spec) if neutral else None
    }

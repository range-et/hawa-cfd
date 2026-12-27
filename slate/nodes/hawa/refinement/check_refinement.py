def check_refinement(request: Dict[str, Any]) -> None:
    import hawa.plugin as _plugin
    import hawa.admission as _admission

    coarse_spec = request['case']
    fine_spec = request['fine_case']
    steps = request.get('steps', 200)

    if 'boundary_set' in coarse_spec or 'boundary_set' in fine_spec:
        raise ValueError('General boundary sets cannot yet be combined with refinement')
    if 'boundary_field' in coarse_spec or 'boundary_field' in fine_spec:
        raise ValueError('Boundary fields cannot yet be combined with refinement')
    if type(steps) is not int or not 1 <= steps <= 10000:
        raise ValueError('Refined steps must be 1..10000')
    if coarse_spec.get('collision', 'bgk').lower() != 'bgk' or fine_spec.get('collision', 'bgk').lower() != 'bgk':
        raise ValueError('Select BGK in both refinement cases')
    if coarse_spec.get('wall_links') or fine_spec.get('wall_links'):
        raise ValueError('Refinement currently uses voxel walls; disable curved walls')
    if coarse_spec.get('moving_bodies') or fine_spec.get('moving_bodies'):
        raise ValueError('Moving bodies cannot be combined with refinement')

    coarse_check = _plugin.check_case(coarse_spec)
    fine_check = _plugin.check_case(fine_spec)
    _admission.check_refinement_budget(
        coarse_check['estimated_peak_mb'],
        fine_check['estimated_peak_mb'],
        coarse_spec.get('memory_limit_mb', 1024)
    )

    lower = fine_spec.get('refinement_lower')
    upper = fine_spec.get('refinement_upper')
    _validate_patch_bounds(coarse_spec['shape'], fine_spec['shape'], lower, upper)

    if not np.isclose(fine_spec['dx'] * 2, coarse_spec['dx']):
        raise ValueError('Fine cell size must be half the coarse size')

    for key in ('speed', 'viscosity', 'density', 'mach'):
        if not np.isclose(fine_spec[key], coarse_spec[key]):
            raise ValueError('Both grids need identical physical conditions')

    if not np.allclose(fine_spec.get('basis', np.eye(3)), coarse_spec.get('basis', np.eye(3))):
        raise ValueError('Grid axes must match')

    basis = np.asarray(coarse_spec.get('basis', np.eye(3)), float)
    expected = np.asarray(coarse_spec.get('origin', [0, 0, 0])) + np.asarray(lower) @ basis * coarse_spec.get('spacing', coarse_spec['dx'])
    actual = np.asarray(fine_spec.get('origin', [0, 0, 0]))
    if not np.allclose(expected, actual, rtol=0, atol=1e-7):
        raise ValueError('Fine grid origin does not match its parent patch: expected %s, got %s' % (expected.tolist(), actual))

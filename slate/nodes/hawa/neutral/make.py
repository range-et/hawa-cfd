def make(spec: Dict[str, Any], context: Any) -> Tuple[Any, Any]:
    validate(spec)
    c = spec['neutral_precursor']
    imported = None
    if spec.get('boundary_field'):
        import hawa.boundary_series as _bs
        imported, metadata = _bs.read(spec['boundary_field']['path'], spec['boundary_field']['sha256'])
        _bs.validate_attachment(spec, imported, metadata)
    ustar = 0.41 * spec['speed'] / math.log1p(c['reference_height_m'] / c['roughness_length_m'])
    accel = np.asarray(c.get('direction', [1.0, 0.0, 0.0])) * ustar ** 2 / (spec['shape'][2] * spec['dx'])
    if c.get('mode') == 'external':
        accel *= 0.0
    dt = spec.get('mach', 0.05) * spec['dx'] / (math.sqrt(3) * spec['speed'])
    f = _build_neutral_flow(spec, context, imported, accel, dt)
    accel_lu = f.units.convert_acceleration_to_lu(accel)
    model = ShiftedRegularizedSGS(scaling_report(spec['dx'], spec['speed'], spec['viscosity'], spec.get('mach', 0.05))['tau_minus_half'],
                                  c.get('smagorinsky_constant', 0.17), accel_lu)
    if imported is not None:
        _reconstruct_initial_stress(f, model, imported)
    solver = lt.Simulation(f, model, [])
    wall = RoughFloor(solver, c['roughness_length_m'])
    if imported is not None and 'initial_wall_velocity' in imported:
        wall.filtered = f.units.convert_velocity_to_lu(f.context.convert_to_tensor(imported['initial_wall_velocity']))
    import hawa.step as _step
    _step.coordinator(solver).register('rough-floor', after_collision=wall.capture, after_stream=wall.apply)
    solver.rough_floor = wall
    if c.get('mode') == 'external':
        import hawa.neutral_external as _ne
        plan = _ne.compile_links(spec)
        wall.link_masks = [torch.tensor(m, device=f.context.device) for m in plan['wall_masks']]
        solver.external_links = _ne.ExternalLinks(solver, plan)
        _step.coordinator(solver).register('external-links', after_collision=solver.external_links.capture, after_stream=solver.external_links.apply)
    return f, solver

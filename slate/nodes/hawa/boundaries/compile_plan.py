def compile_plan(spec: Dict[str, Any]) -> Dict[str, Any]:
    METHOD = 'hawa-nee-v1'
    if spec.get('boundary_method') != METHOD:
        raise ValueError('Boundary set requires explicit boundary_method ' + METHOD)
    if spec.get('moving_bodies') or spec.get('refinement_lower'):
        raise ValueError('NEE boundaries support stationary uniform grid only')
    cs = conditions(spec)
    shape = tuple(spec['shape'])
    for c in cs:
        if c.get('backflow_mode') == 'pressure':
            raise ValueError('Pressure-derived backflow currently requires Neutral Flow external mode')
    if spec.get('boundary_field') and sum(c.get('profile') == 'mapped' for c in cs) != 1:
        raise ValueError('Attached field requires exactly one mapped velocity condition')
    speed = spec['speed']
    for c in cs:
        vel = c.get('velocity', [0.0, 0.0, 0.0])
        if np.linalg.norm(vel) * spec.get('mach', 0.05) / speed > 0.15:
            raise ValueError('Boundary velocity exceeds lattice Mach 0.15')
    for a in range(3):
        if (cs[2 * a]['type'] == 'periodic') != (cs[2 * a + 1]['type'] == 'periodic'):
            raise ValueError('Periodic boundaries must occur in opposite-face pairs')
    active = [i for i, c in enumerate(cs) if c['type'] in ('velocity', 'pressure', 'open')]
    if any(a // 2 != b // 2 for a in active for b in active):
        raise ValueError('Adjacent open/velocity/pressure faces are not qualified; use one opposite-face pair')
    if not any(c['type'] in ('pressure', 'open') for c in cs) and active:
        raise ValueError('Velocity boundaries require a pressure or open reference face')
    solid, owner, indices, donors = _owner_and_donors(spec, cs, shape)
    boundary_nodes = len(indices)
    solid_boundary_nodes = sum(np.count_nonzero(np.take(solid, 0 if i % 2 == 0 else -1, axis=i // 2)) for i in range(6))
    return dict(
        conditions=cs,
        owner=owner,
        indices=indices,
        donors=donors,
        report=dict(
            method=METHOD,
            schema=1,
            boundary_nodes=boundary_nodes,
            solid_boundary_nodes=int(solid_boundary_nodes),
            ownership='disjoint full-node NEE; solid sites excluded',
            limits='stationary uniform grid; one opposite open pair; no atmospheric or nonreflection qualification'
        )
    )

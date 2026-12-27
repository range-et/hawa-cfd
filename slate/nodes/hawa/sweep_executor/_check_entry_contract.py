def _check_entry_contract(value: dict, candidate: dict, spec: dict, req: Any, origin: Any, basis: Any) -> None:
    case_origin, case_basis, _ = domain_geometry(spec)
    if not np.allclose(origin, case_origin, rtol=0.0, atol=1e-10) or not np.allclose(basis, case_basis, rtol=0.0, atol=1e-10):
        raise ValueError('Measurement frame must match the case physical origin and basis')
    if (case_key(spec) != candidate['case_hash'] or _geometry_hash(value['geometry']) != candidate['geometry_hash'] or
        any(getattr(req.identity, key) != candidate[key] for key in ('candidate_id', 'case_hash', 'geometry_hash'))):
        raise ValueError('Prepared geometry/case/measurement identity mismatch')
    if (candidate['speed_m_s'] != spec['speed'] or req.references.speed_m_s != spec['speed'] or
        req.references.density_kg_m3 != spec['density']):
        raise ValueError('Coefficient reference speed/density must match the physical case')
    if not np.allclose(req.references.drag_axis_world, case_basis[0], rtol=0.0, atol=1e-10):
        raise ValueError('Drag axis must follow the actual +X inlet direction')
    body_ids = [body.body_id for body in req.bodies]
    if body_ids != list(value['body_indices']) or value['selected_body_id'] not in value['body_indices']:
        raise ValueError('Measurement body ownership/selection mismatch')

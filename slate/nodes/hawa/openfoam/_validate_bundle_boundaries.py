def _validate_bundle_boundaries(bundle: Any) -> None:
    import hawa.boundary_contracts as _bc
    patch_dicts = []
    for patch in bundle.boundaries:
        cond = patch.condition
        if ('velocity' in cond.model_fields_set and cond.velocity is None) or ('pressure_pa' in cond.model_fields_set and cond.pressure_pa is None):
            raise ValueError('Boundary velocity and pressure_pa must not be explicitly null')
        d = {'id': patch.id, 'face': patch.face, 'condition': {'type': cond.type, 'profile': cond.profile}}
        if hasattr(cond, 'velocity') and cond.velocity is not None:
            d['condition']['velocity'] = cond.velocity
        if hasattr(cond, 'pressure_pa') and cond.pressure_pa is not None:
            d['condition']['pressure_pa'] = cond.pressure_pa
        if hasattr(cond, 'profile_axis') and cond.profile_axis is not None:
            d['condition']['profile_axis'] = cond.profile_axis
        patch_dicts.append(d)
    ordered = _bc.conditions({'boundary_set': {'schema': 1, 'patches': patch_dicts}})
    for axis in range(3):
        pair = (ordered[2 * axis]['type'], ordered[2 * axis + 1]['type'])
        if 'periodic' in pair and pair != ('periodic', 'periodic'):
            raise ValueError('Periodic boundaries must occur in opposite-face pairs')
    if bundle.dimensions == 2:
        if any(c['profile'] == 'parabolic' and c.get('profile_axis') == 2 for c in ordered):
            raise ValueError('2D OpenFOAM extrusion cannot represent a Z-dependent parabolic profile; use dimensions=3 with a resolved Z mesh')
        if bundle.mesh.cells[2] != 1:
            raise ValueError('2D OpenFOAM extrusion requires exactly 1 cell along z')
        if ordered[4]['type'] != 'periodic' or ordered[5]['type'] != 'periodic':
            raise ValueError('2D OpenFOAM extrusion requires periodic z- and z+ faces')
    has_velocity = any(c['type'] == 'velocity' for c in ordered)
    has_pressure = any(c['type'] == 'pressure' for c in ordered)
    if has_velocity and not has_pressure:
        raise ValueError('Velocity inlets require a pressure reference patch')
    if not has_pressure and bundle.mesh.p_ref_cell is None:
        raise ValueError('Closed-domain cases without a pressure patch require mesh.p_ref_cell')

def diagnose_body_resolution(geometry: Any, domain: Any, solid_mask: Any = None) -> Dict[str, Any]:
    shape, dx, _ = _domain(domain)
    solid = _resolve_solid_mask(solid_mask, shape)
    crossing = count_fluid_crossing_links(geometry, domain, solid)
    solid_cells = int(solid.sum())
    min_thickness = min_solid_thickness_cells(solid)
    leaks = crossing > 0 or solid_cells == 0
    hint = (
        f'Thin feature advisory: {crossing} D3Q19 fluid links cross the body '
        f'(min resolved thickness {min_thickness} cells at dx={dx:g} m); '
        'reduce cell size if thin walls must block flow.'
        if leaks else ''
    )
    return {
        'advisory_only': True,
        'crossing_links': crossing,
        'min_thickness_cells': min_thickness,
        'solid_cells': solid_cells,
        'has_thin_feature_leak': leaks,
        'hint': hint,
    }

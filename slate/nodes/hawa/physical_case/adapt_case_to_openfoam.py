def adapt_case_to_openfoam(case: Any) -> Dict[str, Any]:
    c = validate_physical_case(case)
    
    unsupported = {'moving_bodies', 'neutral_atmosphere', 'refinement', 'free_surface', 'thermal', 'compressible'}
    enabled_unsupported = [f for f in unsupported if c.get('physics_flags', {}).get(f, False)]
    if enabled_unsupported:
        raise ValueError('Unsupported OpenFOAM physics: ' + enabled_unsupported[0])
    
    face_map = {'inlet': 'velocity', 'outlet': 'pressure', 'wall': 'wall', 'slip': 'slip', 'periodic': 'periodic', 'pressure': 'pressure'}
    mapped_faces = [face_map[b] for b in c['boundaries']]
    
    cells = [max(1, int(round(s / c['domain']['dx_m']))) for s in c['domain']['size_m']]
    
    return {
        'schema': 'hawa-openfoam-handoff-1',
        'solver': 'simpleFoam',
        'origin_m': list(c['domain']['origin_m']),
        'size_m': list(c['domain']['size_m']),
        'cells': cells,
        'density_kg_m3': float(c['fluid']['density_kg_m3']),
        'nu_m2_s': float(c['fluid']['viscosity_m2_s']),
        'inlet_speed_m_s': float(c['fluid']['speed_m_s']),
        'faces': mapped_faces,
        'probes_m': list(c.get('probes_m', []))
    }

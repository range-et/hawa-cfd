def _cavity_bundle(n: int, reynolds: float) -> Dict[str, Any]:
    nu = 1.0 / float(reynolds)
    zc = 0.05
    probe_defs = [
        ('c_50_25', [0.5, 0.25, zc]),
        ('c_50_50', [0.5, 0.5, zc]),
        ('c_50_75', [0.5, 0.75, zc]),
        ('c_25_50', [0.25, 0.5, zc]),
        ('c_75_50', [0.75, 0.5, zc]),
        ('c_25_75', [0.25, 0.75, zc]),
        ('c_75_75', [0.75, 0.75, zc])
    ]
    walls = [
        {'id': i, 'face': f, 'condition': {'type': 'wall', 'velocity': u}}
        for i, f, u in [
            ('left', 'x-', [0.0, 0.0, 0.0]),
            ('right', 'x+', [0.0, 0.0, 0.0]),
            ('bottom', 'y-', [0.0, 0.0, 0.0]),
            ('lid', 'y+', [1.0, 0.0, 0.0])
        ]
    ] + [
        {'id': i, 'face': f, 'condition': {'type': 'periodic'}}
        for i, f in [('back', 'z-'), ('front', 'z+')]
    ]
    return {
        'schema': SCHEMA,
        'case_id': f'cavity_re{int(round(reynolds))}_n{n}',
        'description': f'Lid-driven 2D cavity (Re={reynolds:g}, n={n}, Example 06 control)',
        'dimensions': 2,
        'domain_origin_m': [0.0, 0.0, 0.0],
        'domain_size_m': [1.0, 1.0, 0.1],
        'density_kg_m3': 1.0,
        'kinematic_viscosity_m2_s': nu,
        'reference_speed_m_s': 1.0,
        'reference_length_m': 1.0,
        'initial_velocity_m_s': [0.0, 0.0, 0.0],
        'pressure_reference_pa': 0.0,
        'boundaries': walls,
        'probes': [{'id': p, 'location_m': loc} for p, loc in probe_defs],
        'pressure_pairs': [
            {'id': 'dp_upper_lr', 'a_probe_id': 'c_75_75', 'b_probe_id': 'c_25_75'},
            {'id': 'dp_mid_lr', 'a_probe_id': 'c_75_50', 'b_probe_id': 'c_25_50'}
        ],
        'mesh': {
            'cells': [n, n, 1],
            'solver': 'simpleFoam',
            'max_iterations': 2000,
            'residual_tolerance': 1e-7,
            'delta_t': 1.0,
            'p_ref_cell': 0,
            'p_ref_value': 0.0
        },
        'provenance': {'adapter_version': ADAPTER_VERSION, 'control_case': '06-cavity'}
    }

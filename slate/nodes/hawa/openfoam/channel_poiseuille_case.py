def channel_poiseuille_case(ny_cells: Any = 20, lx: float = 4.0, ly: float = 1.0, u_max: float = 0.5, nu: float = 0.025, rho: float = 1.225, mach: float = 0.05) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    if type(ny_cells) is not int or ny_cells < 6:
        raise ValueError('ny_cells must be an integer >= 6')
    
    dx = ly / float(ny_cells)
    nx_cells = int(round(lx / dx))
    if abs(nx_cells * dx - lx) > 1e-9:
        raise ValueError('lx must be an exact integer multiple of ly / ny_cells')
    
    nz_nodes = 4
    lz = (nz_nodes - 1) * dx
    zc = 0.5 * lz
    
    spec = _channel_spec(nx_cells, ny_cells, nz_nodes, dx, u_max, nu, rho, mach)
    
    probe_defs = [
        ('p_x1_mid', [0.25 * lx, 0.5 * ly, zc]),
        ('p_x2_mid', [0.5 * lx, 0.5 * ly, zc]),
        ('p_x3_mid', [0.75 * lx, 0.5 * ly, zc]),
        ('p_x2_y20', [0.5 * lx, 0.2 * ly, zc]),
        ('p_x2_y35', [0.5 * lx, 0.35 * ly, zc]),
        ('p_x2_y65', [0.5 * lx, 0.65 * ly, zc]),
        ('p_x2_y80', [0.5 * lx, 0.8 * ly, zc])
    ]
    
    pairs = [
        {'id': 'dp_x1_x3', 'a_probe_id': 'p_x1_mid', 'b_probe_id': 'p_x3_mid'},
        {'id': 'dp_x1_x2', 'a_probe_id': 'p_x1_mid', 'b_probe_id': 'p_x2_mid'},
        {'id': 'dp_x2_x3', 'a_probe_id': 'p_x2_mid', 'b_probe_id': 'p_x3_mid'}
    ]
    
    mesh = {
        'cells': [nx_cells, ny_cells, 1],
        'solver': 'simpleFoam',
        'max_iterations': 2000,
        'residual_tolerance': 1e-7,
        'delta_t': 1.0
    }
    
    bundle = bundle_from_hawa_spec(
        f'channel_poiseuille_ny{ny_cells}',
        f'Laminar 2D Poiseuille channel (Re={u_max * ly / nu:g}, ny={ny_cells})',
        spec,
        [{'id': pid, 'location_m': loc} for pid, loc in probe_defs],
        pairs,
        mesh,
        dimensions=2,
        provenance={'adapter_version': ADAPTER_VERSION, 'control_case': '07-channel'}
    )
    
    analytic = _channel_analytic(probe_defs, pairs, lx, ly, u_max, nu, rho)
    
    return spec, bundle, analytic

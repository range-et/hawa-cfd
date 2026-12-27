def _channel_spec(nx_cells: int, ny_cells: int, nz_nodes: int, dx: float, u_max: float, nu: float, rho: float, mach: float) -> Dict[str, Any]:
    patches = [
        {'id': 'inlet', 'face': 'x-', 'condition': {'type': 'velocity', 'velocity': [u_max, 0.0, 0.0], 'profile': 'parabolic', 'profile_axis': 1}},
        {'id': 'outlet', 'face': 'x+', 'condition': {'type': 'pressure', 'pressure_pa': 0.0}},
        {'id': 'bottom', 'face': 'y-', 'condition': {'type': 'wall', 'velocity': [0.0, 0.0, 0.0]}},
        {'id': 'top', 'face': 'y+', 'condition': {'type': 'wall', 'velocity': [0.0, 0.0, 0.0]}},
        {'id': 'back', 'face': 'z-', 'condition': {'type': 'periodic'}},
        {'id': 'front', 'face': 'z+', 'condition': {'type': 'periodic'}}
    ]
    spec = {
        'shape': [nx_cells + 1, ny_cells + 1, nz_nodes],
        'dx': dx,
        'speed': float(u_max),
        'viscosity': float(nu),
        'density': float(rho),
        'mach': float(mach),
        'collision': 'bgk',
        'initial_velocity': [float(2.0 * u_max / 3.0), 0.0, 0.0],
        'boundary_method': 'hawa-nee-v1',
        'boundary_set': {'schema': 1, 'patches': patches}
    }
    return spec

def _check_boundary_faces(spec: Any, speed: float, mach: float, neutral: bool) -> bool:
    collision = spec.get('collision', 'regularized')
    if collision not in ('bgk', 'trt', 'regularized', 'smagorinsky', 'smagorinsky-v1', 'shifted-regularized-sgs-v1'):
        raise ValueError('Wind collision must be bgk, trt, regularized, smagorinsky or smagorinsky-v1')
    if spec.get('collision') == 'shifted-regularized-sgs-v1' and not neutral:
        raise ValueError('Shifted SGS requires the explicit experimental neutral precursor contract')
    
    general = bool(spec.get('boundary_set'))
    allowed = {'inlet', 'outlet', 'wall', 'slip', 'periodic'}
    boundaries = spec.get('boundaries', ['inlet', 'outlet', 'periodic', 'periodic', 'wall', 'slip'])
    
    if len(boundaries) != 6 or any(b not in allowed for b in boundaries):
        raise ValueError('Six face boundary types are required')
    
    if not general and not neutral and (boundaries[:2] != ['inlet', 'outlet'] or any(b in ('inlet', 'outlet') for b in boundaries[2:])):
        raise ValueError('This release uses inlet at X- and outlet at X+; rotate the domain for another wind direction')
    
    for axis in range(3):
        pair = boundaries[2 * axis:2 * axis + 2]
        if 'periodic' in pair and pair != ['periodic', 'periodic']:
            raise ValueError('Periodic boundaries must occur in opposite-face pairs')
    
    initial = np.asarray(spec.get('initial_velocity', [speed, 0.0, 0.0]), dtype=float)
    if initial.shape != (3,) or not np.isfinite(initial).all() or np.linalg.norm(initial) * mach / speed > 0.15:
        raise ValueError('Initial velocity requires three finite components within lattice Mach 0.15')
    
    return general

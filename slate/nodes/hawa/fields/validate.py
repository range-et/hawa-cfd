def validate(arrays: Dict[str, Any], meta: Any) -> int:
    required = {'velocity', 'pressure', 'density'}
    if not required.issubset(arrays) or not isinstance(meta, dict) or not isinstance(meta.get('case'), dict):
        raise ValueError('Frame requires velocity, pressure, density and case metadata')
    
    shape = arrays['pressure'].shape
    if len(shape) not in (2, 3) or min(shape) < 3:
        raise ValueError('Frame field shapes do not match a 2D or 3D lattice')
    if arrays['velocity'].shape != (len(shape),) + shape or arrays['density'].shape != shape:
        raise ValueError('Frame field shapes do not match a 2D or 3D lattice')
    
    if any(not np.isfinite(arrays[k]).all() for k in required):
        raise ValueError('Frame fields must be finite')
    if np.any(arrays['density'] <= 0):
        raise ValueError('Frame density must be positive')
    
    for key in ('solid', 'boundary_nodes'):
        if key in arrays:
            if arrays[key].shape != shape or arrays[key].dtype != bool:
                raise ValueError('Frame ' + key.replace('_', ' ') + ' mask must be a matching boolean array')
    
    if 'strain_rate' in arrays:
        if arrays['strain_rate'].shape != (3, 3) + shape or not np.isfinite(arrays['strain_rate']).all():
            raise ValueError('Frame strain rate must be a finite 3x3 tensor on the lattice')
    
    if 'wall_velocity' in arrays:
        if arrays['wall_velocity'].shape != (3,) + shape[:2] or not np.isfinite(arrays['wall_velocity']).all():
            raise ValueError('Frame wall velocity must be finite on the ground plane')
    
    size = sum(a.nbytes for a in arrays.values())
    if size > MAX_BYTES:
        raise ValueError('Frame exceeds 256 MiB budget')
    return int(size)

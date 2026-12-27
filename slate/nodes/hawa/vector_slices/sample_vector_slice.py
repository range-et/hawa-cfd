def sample_vector_slice(velocity: Any, solid: Any, axis: Any, index: Any, stride: Any = 1, projection: Any = 'in-plane', scale: Any = 1.0) -> Dict[str, Any]:
    # Validate inputs
    velocity = np.asarray(velocity, dtype=np.float64)
    solid = np.asarray(solid, dtype=bool)
    
    if velocity.shape != (3, *solid.shape):
        raise ValueError('velocity (3,nx,ny,nz) finite and matching solid (nx,ny,nz) required')
    if not np.all(np.isfinite(velocity)):
        raise ValueError('velocity (3,nx,ny,nz) finite and matching solid (nx,ny,nz) required')
    
    if not isinstance(axis, int) or isinstance(axis, bool) or axis not in (0, 1, 2):
        raise ValueError('axis must be 0, 1, or 2')
    
    if not isinstance(index, int) or isinstance(index, bool) or not (0 <= index < solid.shape[axis]):
        raise ValueError('slice index out of range')
    
    if not isinstance(stride, int) or isinstance(stride, bool) or stride < 1:
        raise ValueError('stride must be >= 1')
    
    if projection not in ('in-plane', '3d'):
        raise ValueError('projection must be in-plane or 3d')
    
    if not isinstance(scale, (int, float)) or isinstance(scale, bool) or scale <= 0 or not math.isfinite(scale):
        raise ValueError('scale must be positive finite')
    
    # Slice velocity and mask (copy to avoid mutating caller snapshot)
    slices = [slice(None)] * 4
    slices[0] = slice(None)  # vector components
    slices[axis + 1] = index
    u_slice = velocity[tuple(slices)].copy()
    
    mask_slices = [slice(None)] * 3
    mask_slices[axis] = index
    mask_slice = solid[tuple(mask_slices)]
    
    # Subsample by stride
    u_slice = u_slice[:, ::stride, ::stride]
    mask_slice = mask_slice[::stride, ::stride]
    
    # Compute speed
    speed = np.linalg.norm(u_slice, axis=0)
    
    # Apply projection
    if projection == 'in-plane':
        u_slice[axis] = 0.0
    
    # Apply mask
    valid = ~mask_slice
    u_slice = np.where(valid, u_slice, 0.0)
    
    return {
        'axis': int(axis),
        'index': int(index),
        'stride': int(stride),
        'projection': projection,
        'vectors': u_slice * float(scale),
        'speed': np.where(valid, speed, np.nan),
        'valid': valid
    }

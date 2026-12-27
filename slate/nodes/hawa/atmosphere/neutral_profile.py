def neutral_profile(height_m: Any, reference_velocity: Any, reference_height_m: Any, roughness_length_m: Any, normal: Any = (0.0, 0.0, 1.0)) -> np.ndarray:
    z0 = _positive(roughness_length_m, 'roughness length')
    href = _positive(reference_height_m, 'reference height')
    if href <= z0:
        raise ValueError('Reference height must be above the roughness length')
    
    h = np.asarray(height_m, dtype=float)
    velocity = np.asarray(reference_velocity, dtype=float)
    n = _normal(normal)
    
    if not np.isfinite(h).all() or np.any(h < 0.0):
        raise ValueError('Profile heights must be finite and nonnegative')
    if velocity.shape != (3,) or not np.isfinite(velocity).all():
        raise ValueError('Reference velocity must contain three finite components')
    if abs(velocity @ n) > 1e-10 * max(1.0, np.linalg.norm(velocity)):
        raise ValueError('Reference velocity must be tangential to the surface')
    
    with np.errstate(over='ignore', invalid='ignore'):
        result = _log_height_ratio(h, z0)[..., None] / _log_height_ratio(href, z0) * velocity
        if not np.isfinite(result).all():
            raise ValueError('Profile parameters exceed numerical range')
    return result

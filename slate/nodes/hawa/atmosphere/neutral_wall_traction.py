def neutral_wall_traction(velocity_m_s: Any, sample_height_m: Any, roughness_length_m: Any, density_kg_m3: Any = 1.225, normal: Any = (0.0, 0.0, 1.0), kappa: Any = 0.41) -> Dict[str, Any]:
    z0 = _positive(roughness_length_m, 'roughness length')
    h = _positive(sample_height_m, 'sample height')
    rho = _positive(density_kg_m3, 'density')
    k = _positive(kappa, 'von Karman constant')
    
    if h <= z0:
        raise ValueError('Wall sample must be above the roughness length')
    
    u = np.asarray(velocity_m_s, dtype=float)
    n = _normal(normal)
    
    if u.ndim < 1 or u.shape[-1] != 3 or not np.isfinite(u).all():
        raise ValueError('Wall velocity must have finite trailing vector components')
    
    tangent = u - np.sum(u * n, axis=-1)[..., None] * n
    speed = np.linalg.norm(tangent, axis=-1)
    factor = k / _log_height_ratio(h, z0)
    
    with np.errstate(over='ignore', invalid='ignore'):
        traction = -rho * factor ** 2 * speed[..., None] * tangent
        if not np.isfinite(traction).all() or not np.isfinite(factor * speed).all():
            raise ValueError('Wall parameters exceed numerical range')
    
    return {'traction_on_fluid_pa': traction, 'friction_velocity_m_s': factor * speed}

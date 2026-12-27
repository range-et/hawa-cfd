def compute_turbulence_statistics(u_history: Any) -> Dict[str, Any]:
    u = np.asarray(u_history, dtype=np.float64)
    if u.ndim < 2 or u.shape[0] < 2 or u.shape[1] != 3 or not np.isfinite(u).all():
        raise ValueError('u_history must be finite with shape (T>=2, 3, ...)')
    
    mean_u = np.asarray(np.mean(u, axis=0), dtype=np.float64)
    fluct = u - mean_u[None, ...]
    var = np.mean(fluct * fluct, axis=0)
    tke = np.asarray(0.5 * np.sum(var, axis=0), dtype=np.float64)
    mean_speed = np.linalg.norm(mean_u, axis=0)
    ti = np.asarray(np.sqrt((2.0 / 3.0) * tke) / np.maximum(mean_speed, 1e-12), dtype=np.float64)
    
    return {'mean_u': mean_u, 'tke': tke, 'turbulence_intensity': ti}

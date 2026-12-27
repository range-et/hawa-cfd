def grid(spec: Dict[str, Any]) -> np.ndarray:
    default = spec['neutral_precursor']['roughness_length_m']
    n = spec['shape'][:2]
    data = spec.get('wall_roughness')
    
    if data is None:
        return np.full(n, default, float)
    
    if not isinstance(data, dict) or data.get('schema') != 1 or data.get('face') != 'z-':
        raise ValueError('Wall roughness requires schema 1 on Z-')
    
    values = np.asarray(data.get('length_m'), float)
    if not (values.shape == (n[0] * n[1],) and 
            np.isfinite(values).all() and 
            not np.any(values <= 0) and 
            not np.any(values >= spec['dx'] / 2.0)):
        raise ValueError('Roughness requires one finite 0 < z0 < dx/2 value per ground column')
    
    return values.reshape(n)

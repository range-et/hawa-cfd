def poiseuille_analytic_profile(y: Any, height: Any, force_x: Any, viscosity: Any) -> np.ndarray:
    # Validate height
    if not isinstance(height, (int, float)) or isinstance(height, bool) or not math.isfinite(height) or height <= 0:
        raise ValueError('height and viscosity must be positive finite numbers; force_x must be finite')
    
    # Validate viscosity
    if not isinstance(viscosity, (int, float)) or isinstance(viscosity, bool) or not math.isfinite(viscosity) or viscosity <= 0:
        raise ValueError('height and viscosity must be positive finite numbers; force_x must be finite')
    
    # Validate force_x
    if not isinstance(force_x, (int, float)) or isinstance(force_x, bool) or not math.isfinite(force_x):
        raise ValueError('height and viscosity must be positive finite numbers; force_x must be finite')
    
    # Convert y to numpy array
    y_arr = np.asarray(y, dtype=np.float64)
    
    # Validate y array
    if not np.isfinite(y_arr).all():
        raise ValueError('y coordinates must lie in [0, height]')
    
    if not np.all((y_arr >= 0.0) & (y_arr <= float(height))):
        raise ValueError('y coordinates must lie in [0, height]')
    
    # Compute parabolic profile
    return (float(force_x) / (2.0 * float(viscosity))) * y_arr * (float(height) - y_arr)

def operating_point(polar: Dict[str, Any], alpha: float) -> Dict[str, Any]:
    a = np.array([r[:3] for r in polar['rows']])
    
    if not np.isfinite(alpha) or alpha < a[0, 0] or alpha > a[-1, 0]:
        raise ValueError('Angle outside polar: extrapolation is disabled')
    
    cl = np.interp(alpha, a[:, 0], a[:, 1])
    cd = np.interp(alpha, a[:, 0], a[:, 2])
    
    # Check if cm is available in all rows
    has_cm = all(len(r) > 3 and r[3] is not None for r in polar['rows'])
    if has_cm:
        cm_values = np.array([r[3] for r in polar['rows']])
        cm = np.interp(alpha, a[:, 0], cm_values)
    else:
        cm = None
    
    lift_drag = cl / cd if cd > 0.0 else None
    
    return {
        'alpha': alpha,
        'cl': cl,
        'cd': cd,
        'cm': cm,
        'lift_drag': lift_drag
    }

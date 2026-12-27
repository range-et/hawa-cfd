def evaluate_aij_hit_rate(predicted: Any, reference: Any, abs_tol: Any = 0.05, rel_tol: Any = 0.25) -> Dict[str, float]:
    # Validate tolerances
    for tol_val, name in [(abs_tol, 'abs_tol'), (rel_tol, 'rel_tol')]:
        if isinstance(tol_val, bool) or not isinstance(tol_val, (int, float)):
            raise ValueError('abs_tol and rel_tol must be finite nonnegative numbers')
        if not math.isfinite(tol_val) or tol_val < 0:
            raise ValueError('abs_tol and rel_tol must be finite nonnegative numbers')
    
    # Convert inputs to numpy arrays
    p = np.asarray(predicted, dtype=np.float64).ravel()
    r = np.asarray(reference, dtype=np.float64).ravel()
    
    # Validate arrays
    if len(p) < 1 or p.shape != r.shape:
        raise ValueError('predicted and reference must be nonempty finite arrays of equal size')
    if not (np.isfinite(p).all() and np.isfinite(r).all()):
        raise ValueError('predicted and reference must be nonempty finite arrays of equal size')
    
    # Compute errors and tolerances
    err = np.abs(p - r)
    tol = np.maximum(float(abs_tol), float(rel_tol) * np.abs(r))
    hit_rate = float(np.mean(err <= tol))
    
    # Compute RMS error and relative L2 error
    rms_error = float(np.sqrt(np.mean(err ** 2)))
    rel_l2 = float(np.linalg.norm(p - r) / max(float(np.linalg.norm(r)), 1e-12))
    
    return {'hit_rate': hit_rate, 'rms_error': rms_error, 'relative_l2': rel_l2}

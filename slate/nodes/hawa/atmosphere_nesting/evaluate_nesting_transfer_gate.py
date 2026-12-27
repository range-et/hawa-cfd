def evaluate_nesting_transfer_gate(parent_mean: Any, child_mean: Any, parent_tke: Any, child_tke: Any, max_mean_rms: Any = 0.10, max_tke_l2: Any = 0.25, min_hit_rate: Any = 0.66) -> Dict[str, Any]:
    # Validate thresholds
    for name, val in [('max_mean_rms', max_mean_rms), ('max_tke_l2', max_tke_l2), ('min_hit_rate', min_hit_rate)]:
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
            raise ValueError('Invalid nesting gate thresholds')
        if name in ['max_mean_rms', 'max_tke_l2'] and val <= 0:
            raise ValueError('Invalid nesting gate thresholds')
        if name == 'min_hit_rate' and (val <= 0 or val > 1):
            raise ValueError('Invalid nesting gate thresholds')
    
    # Compute metrics using evaluate_aij_hit_rate
    mean_metrics = evaluate_aij_hit_rate(child_mean, parent_mean)
    tke_metrics = evaluate_aij_hit_rate(child_tke, parent_tke)
    
    # Evaluate gates
    mean_ok = mean_metrics['rms_error'] <= float(max_mean_rms)
    hit_ok = mean_metrics['hit_rate'] >= float(min_hit_rate)
    tke_ok = tke_metrics['relative_l2'] <= float(max_tke_l2)
    
    # Build result
    passed = bool(mean_ok and hit_ok and tke_ok)
    failures = [name for name, ok in [('mean_rms', mean_ok), ('hit_rate', hit_ok), ('tke_l2', tke_ok)] if not ok]
    
    return {
        'passed': passed,
        'mean_rms_error': mean_metrics['rms_error'],
        'mean_hit_rate': mean_metrics['hit_rate'],
        'tke_relative_l2': tke_metrics['relative_l2'],
        'failures': failures
    }

def evaluate_validation_gate(metrics: Any, limits: Any) -> Dict[str, Any]:
    if not isinstance(metrics, dict) or not isinstance(limits, dict) or len(limits) == 0:
        raise ValueError('metrics and nonempty limits dicts are required')
    
    checks: List[Dict[str, Any]] = []
    failures: List[str] = []
    
    for key in sorted(limits.keys()):
        bound = limits[key]
        if not isinstance(bound, dict) or not set(bound).issubset({'min', 'max'}) or len(bound) == 0:
            raise ValueError('Each limit requires min and/or max')
        for bval in bound.values():
            if isinstance(bval, bool) or not isinstance(bval, (int, float)) or not math.isfinite(bval):
                raise ValueError('Limit bounds must be finite numbers')
        if 'min' in bound and 'max' in bound and bound['min'] > bound['max']:
            raise ValueError('Limit min must be <= max')
        
        val = metrics.get(key)
        if key not in metrics or isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
            checks.append({'metric': key, 'value': val, 'bound': bound, 'passed': False})
            failures.append(key)
            continue
        
        ok = True
        if 'min' in bound and val < bound['min']:
            ok = False
        if 'max' in bound and val > bound['max']:
            ok = False
        
        checks.append({'metric': key, 'value': val, 'bound': bound, 'passed': ok})
        if not ok:
            failures.append(key)
    
    return {'passed': len(failures) == 0, 'checks': checks, 'failures': failures}

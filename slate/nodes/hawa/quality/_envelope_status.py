def _envelope_status(valid: bool, maximum: Optional[float], deviation: Optional[float], iteration: int, time_seconds: float, old: Dict[str, Any]) -> Tuple[str, str, List[str], Optional[Dict[str, Any]], Dict[str, Any]]:
    reasons: List[str] = []
    violations: List[Dict[str, Any]] = []
    state: str = 'within-tested-envelope'
    
    if not valid or maximum is None or deviation is None or maximum < 0 or deviation < 0:
        state = 'rejected'
        reasons = [f'Nonfinite populations, nonpositive density or no fluid cells at step {iteration} (t={time_seconds:.6g} s)']
        violations = [{'quantity': 'finite_positive_fluid', 'value': False, 'limit': True}]
    else:
        if maximum > 0.15 or deviation > 0.1:
            state = 'rejected'
            limits = (0.15, 0.1)
        elif maximum > 0.1 or deviation > 0.05:
            state = 'warning'
            limits = (0.1, 0.05)
        else:
            limits = (0.1, 0.05)
        
        for qty, val, lim in [('max_lattice_mach', maximum, limits[0]), ('max_density_deviation', deviation, limits[1])]:
            if val > lim:
                density_metric = qty == 'max_density_deviation'
                scale = 100 if density_metric else 1
                amount = val * scale
                bound = lim * scale
                displayed = f'{amount:.6g}'
                threshold = f'{bound:.6g}'
                if displayed == threshold:
                    displayed = repr(amount)
                label, unit = ('density deviation', '%') if density_metric else ('lattice Mach', '')
                reasons.append(f'Sampled {label} {displayed}{unit} > {threshold}{unit} at step {iteration} (t={time_seconds:.6g} s)')
                violations.append({'quantity': qty, 'value': val, 'limit': lim})
    
    trigger = {'status': state, 'iteration': iteration, 'time_seconds': time_seconds, 'violations': violations} if violations else None
    
    rank = {'unchecked': -1, 'within-tested-envelope': 0, 'warning': 1, 'rejected': 2}
    worst = old.get('status', 'unchecked')
    if rank[state] > rank[worst]:
        worst = state
    elif rank[worst] > 0:
        reasons = old.get('reasons', reasons)
        trigger = old.get('trigger', trigger)
    
    peaks: Dict[str, Any] = {}
    for q, val in (('lattice_mach', maximum), ('density_deviation', deviation)):
        key = 'peak_sampled_' + q
        prev = old.get(key, 0)
        inc = val is not None and val > prev
        peaks[key] = val if inc else prev
        peaks[key + '_iteration'] = iteration if inc else old.get(key + '_iteration')
    
    return worst, state, reasons, trigger, peaks

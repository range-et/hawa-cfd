def _compare_pressure_pairs(bundle: Dict[str, Any], hawa_result: Dict[str, Any], openfoam_result: Dict[str, Any], analytic: Any, q_ref: float) -> Tuple[List[Dict[str, Any]], List[float]]:
    pair_rows: List[Dict[str, Any]] = []
    dp_errs: List[float] = []
    locations = {p['id']: np.asarray(p['location_m'], float) for p in bundle['probes']}
    
    for pair in bundle.get('pressure_pairs', []):
        pair_id = pair['id']
        if pair_id not in hawa_result['pressure_pairs'] or pair_id not in openfoam_result['pressure_pairs']:
            raise ValueError('Missing required pressure pair in solver results: ' + pair_id)
        
        hp = hawa_result['pressure_pairs'][pair_id]
        op = openfoam_result['pressure_pairs'][pair_id]
        
        if not (math.isfinite(float(hp['delta_p_pa'])) and math.isfinite(float(hp['gradient_pa_m']))):
            raise ValueError('Pressure pair measurements must be finite: ' + pair_id)
        if not (math.isfinite(float(op['delta_p_pa'])) and math.isfinite(float(op['gradient_pa_m']))):
            raise ValueError('Pressure pair measurements must be finite: ' + pair_id)
        
        abs_dp = abs(float(hp['delta_p_pa']) - float(op['delta_p_pa']))
        scale_p = max(abs(float(op['delta_p_pa'])), q_ref)
        norm_dp = abs_dp / scale_p
        
        distance = float(np.linalg.norm(locations[pair['b_probe_id']] - locations[pair['a_probe_id']]))
        gradient_error = abs(float(hp['gradient_pa_m']) - float(op['gradient_pa_m']))
        norm_gradient = gradient_error * distance / scale_p
        
        row = {
            'id': pair_id,
            'hawa_delta_p_pa': float(hp['delta_p_pa']),
            'openfoam_delta_p_pa': float(op['delta_p_pa']),
            'abs_delta_p_err_pa': abs_dp,
            'norm_delta_p_err': norm_dp,
            'hawa_gradient_pa_m': float(hp['gradient_pa_m']),
            'openfoam_gradient_pa_m': float(op['gradient_pa_m']),
            'abs_gradient_err_pa_m': gradient_error,
            'norm_gradient_err': norm_gradient
        }
        
        if analytic is not None and pair_id in analytic.get('pressure_pairs', {}):
            ap = analytic['pressure_pairs'][pair_id]
            if not all(math.isfinite(float(ap[k])) for k in ('delta_p_pa', 'gradient_pa_m')):
                raise ValueError('Analytic pressure pair measurements must be finite')
            a_dp = float(ap['delta_p_pa'])
            a_scale = max(abs(a_dp), q_ref)
            row['analytic_delta_p_pa'] = a_dp
            row['analytic_gradient_pa_m'] = float(ap['gradient_pa_m'])
            row['hawa_vs_analytic_norm_dp'] = abs(float(hp['delta_p_pa']) - a_dp) / a_scale
            row['openfoam_vs_analytic_norm_dp'] = abs(float(op['delta_p_pa']) - a_dp) / a_scale
        
        pair_rows.append(row)
        dp_errs.append(norm_dp)
    
    return pair_rows, dp_errs

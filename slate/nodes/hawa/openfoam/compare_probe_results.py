def compare_probe_results(bundle: Dict[str, Any], hawa_result: Dict[str, Any], openfoam_result: Dict[str, Any], analytic: Any = None, velocity_tol: Any = None, pressure_tol: Any = None) -> Dict[str, Any]:
    validate_bundle(bundle)
    if velocity_tol is not None:
        if not (isinstance(velocity_tol, (int, float)) and math.isfinite(velocity_tol) and velocity_tol >= 0):
            raise ValueError('Comparison tolerances must be finite and nonnegative')
    if pressure_tol is not None:
        if not (isinstance(pressure_tol, (int, float)) and math.isfinite(pressure_tol) and pressure_tol >= 0):
            raise ValueError('Comparison tolerances must be finite and nonnegative')
    u_ref = float(bundle['reference_speed_m_s'])
    q_ref = 0.5 * float(bundle['density_kg_m3']) * u_ref * u_ref
    if not (math.isfinite(q_ref) and q_ref > 0):
        raise ValueError('Comparison pressure scale must be finite and positive')
    probe_entries, u_errs = _compare_probes(bundle, hawa_result, openfoam_result, analytic, u_ref)
    pair_rows, dp_errs = _compare_pressure_pairs(bundle, hawa_result, openfoam_result, analytic, q_ref)
    u_l2 = float(math.sqrt(sum(e * e for e in u_errs) / len(u_errs))) if u_errs else 0.0
    u_linf = float(max(u_errs)) if u_errs else 0.0
    dp_linf = float(max(dp_errs)) if dp_errs else 0.0
    failures = []
    if velocity_tol is not None:
        for row in probe_entries:
            if row['norm_velocity_err'] > velocity_tol:
                failures.append(f"probe {row['id']} norm_velocity_err {row['norm_velocity_err']:.4g} > {velocity_tol}")
    if pressure_tol is not None:
        for row in pair_rows:
            if row['norm_delta_p_err'] > pressure_tol:
                failures.append(f"pair {row['id']} norm_delta_p_err {row['norm_delta_p_err']:.4g} > {pressure_tol}")
            if row['norm_gradient_err'] > pressure_tol:
                failures.append(f"pair {row['id']} norm_gradient_err {row['norm_gradient_err']:.4g} > {pressure_tol}")
    result = {
        'case_id': bundle['case_id'],
        'velocity_l2_norm': u_l2,
        'velocity_linf_norm': u_linf,
        'pressure_pair_linf_norm': dp_linf,
        'passed': len(failures) == 0,
        'failures': failures,
        'probes': probe_entries,
        'pressure_pairs': pair_rows
    }
    json.dumps(result, allow_nan=False)
    return result

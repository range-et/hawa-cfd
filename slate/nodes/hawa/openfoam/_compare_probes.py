def _compare_probes(bundle: Dict[str, Any], hawa_result: Dict[str, Any], openfoam_result: Dict[str, Any], analytic: Any, u_ref: float) -> Tuple[List[Dict[str, Any]], List[float]]:
    probe_entries = []
    u_errs = []
    for probe in bundle['probes']:
        pid = probe['id']
        if pid not in hawa_result['probes'] or pid not in openfoam_result['probes']:
            raise ValueError('Missing required probe in solver results: ' + pid)
        uh = np.asarray(hawa_result['probes'][pid]['velocity_m_s'], float)
        uo = np.asarray(openfoam_result['probes'][pid]['velocity_m_s'], float)
        if uh.shape != (3,) or not np.isfinite(uh).all():
            raise ValueError('Probe velocities must be finite three-component vectors: ' + pid)
        if uo.shape != (3,) or not np.isfinite(uo).all():
            raise ValueError('Probe velocities must be finite three-component vectors: ' + pid)
        hp = hawa_result['probes'][pid]['pressure_pa']
        op = openfoam_result['probes'][pid]['pressure_pa']
        if not np.isfinite(hp) or not np.isfinite(op):
            raise ValueError('Probe pressures must be finite: ' + pid)
        diff = float(np.linalg.norm(uh - uo))
        if not math.isfinite(diff):
            raise ValueError('Non-finite velocity comparison: ' + pid)
        norm_err = diff / u_ref
        u_errs.append(norm_err)
        row = {
            'id': pid,
            'location_m': list(probe['location_m']),
            'hawa_velocity_m_s': uh.tolist(),
            'openfoam_velocity_m_s': uo.tolist(),
            'abs_velocity_err_m_s': diff,
            'norm_velocity_err': norm_err,
            'hawa_pressure_pa': float(hp),
            'openfoam_pressure_pa': float(op)
        }
        if analytic is not None and pid in analytic.get('probes', {}):
            ua = np.asarray(analytic['probes'][pid]['velocity_m_s'], float)
            if ua.shape != (3,) or not np.isfinite(ua).all():
                raise ValueError('Analytic velocities must be finite three-component vectors')
            row['analytic_velocity_m_s'] = ua.tolist()
            hawa_vs_analytic_norm_u = float(np.linalg.norm(uh - ua)) / u_ref
            openfoam_vs_analytic_norm_u = float(np.linalg.norm(uo - ua)) / u_ref
            row['hawa_vs_analytic_norm_u'] = hawa_vs_analytic_norm_u
            row['openfoam_vs_analytic_norm_u'] = openfoam_vs_analytic_norm_u
        probe_entries.append(row)
    return probe_entries, u_errs

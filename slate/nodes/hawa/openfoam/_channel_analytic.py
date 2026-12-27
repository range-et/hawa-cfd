def _channel_analytic(probe_defs: Any, pairs: Any, lx: float, ly: float, u_max: float, nu: float, rho: float) -> Dict[str, Any]:
    dpdx = -8.0 * rho * nu * u_max / (ly ** 2)
    analytic_probes: Dict[str, Dict[str, Any]] = {}
    for pid, loc in probe_defs:
        eta = loc[1] / ly
        ux = 4.0 * u_max * eta * (1.0 - eta)
        p_pa = -dpdx * (lx - loc[0])
        analytic_probes[pid] = {'velocity_m_s': [ux, 0.0, 0.0], 'pressure_pa': p_pa}
    analytic_pairs: Dict[str, Dict[str, Any]] = {}
    loc_map = dict(probe_defs)
    for pair in pairs:
        pa = analytic_probes[pair['a_probe_id']]['pressure_pa']
        pb = analytic_probes[pair['b_probe_id']]['pressure_pa']
        la = np.asarray(loc_map[pair['a_probe_id']], dtype=float)
        lb = np.asarray(loc_map[pair['b_probe_id']], dtype=float)
        dist = float(np.linalg.norm(lb - la))
        analytic_pairs[pair['id']] = {'delta_p_pa': pa - pb, 'gradient_pa_m': (pb - pa) / dist, 'distance_m': dist}
    return {'dp_dx_pa_m': dpdx, 'probes': analytic_probes, 'pressure_pairs': analytic_pairs}

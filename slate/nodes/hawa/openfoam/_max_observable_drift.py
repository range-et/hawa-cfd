def _max_observable_drift(prev_probes: Dict[str, Any], cur_probes: Dict[str, Any], prev_pairs: Dict[str, Any], cur_pairs: Dict[str, Any], u_scale: float, p_scale: float) -> float:
    max_u = 0.0
    for pid in cur_probes:
        du = np.linalg.norm(np.asarray(cur_probes[pid]['velocity_m_s']) - np.asarray(prev_probes[pid]['velocity_m_s']))
        max_u = max(max_u, float(du) / u_scale)
    
    max_dp = 0.0
    for pair_id in cur_pairs:
        ddp = abs(cur_pairs[pair_id]['delta_p_pa'] - prev_pairs[pair_id]['delta_p_pa'])
        max_dp = max(max_dp, float(ddp) / p_scale)
    
    return float(max(max_u, max_dp))

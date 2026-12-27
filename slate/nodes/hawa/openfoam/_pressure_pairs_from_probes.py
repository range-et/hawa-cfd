def _pressure_pairs_from_probes(bundle: Dict[str, Any], probe_map: Dict[str, Any]) -> Dict[str, Any]:
    loc_by_id = {p['id']: np.asarray(p['location_m'], dtype=float) for p in bundle['probes']}
    out = {}
    for pair in bundle.get('pressure_pairs', []):
        pa = float(probe_map[pair['a_probe_id']]['pressure_pa'])
        pb = float(probe_map[pair['b_probe_id']]['pressure_pa'])
        dist = float(np.linalg.norm(loc_by_id[pair['b_probe_id']] - loc_by_id[pair['a_probe_id']]))
        out[pair['id']] = {
            'delta_p_pa': pa - pb,
            'gradient_pa_m': (pb - pa) / dist,
            'distance_m': dist
        }
    return out

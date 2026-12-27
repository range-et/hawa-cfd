def _sample_hawa_bundle(bundle: Dict[str, Any], velocity: Any, pressure: Any, axes: Any, solid: Any = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    locs = [p['location_m'] for p in bundle['probes']]
    values = sample_regular_grid(velocity, pressure, axes, locs, solid=solid)
    probes_out = {}
    for probe, (loc, p_pa) in zip(bundle['probes'], values):
        u3 = [float(v) for v in loc]
        probes_out[probe['id']] = {
            'location_m': list(probe['location_m']),
            'velocity_m_s': u3,
            'pressure_pa': float(p_pa)
        }
    return probes_out, _pressure_pairs_from_probes(bundle, probes_out)

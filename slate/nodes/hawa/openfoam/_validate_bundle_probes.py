def _validate_bundle_probes(bundle: Any) -> None:
    if bundle.mesh.p_ref_cell is not None and bundle.mesh.p_ref_cell >= math.prod(bundle.mesh.cells):
        raise ValueError('mesh.p_ref_cell must be inside the generated cell count')
    origin = np.asarray(bundle.domain_origin_m, dtype=float)
    upper = origin + np.asarray(bundle.domain_size_m, dtype=float)
    probe_coords: dict[str, np.ndarray] = {}
    for probe in bundle.probes:
        if probe.id in probe_coords:
            raise ValueError('Duplicate probe id: ' + probe.id)
        loc = np.asarray(probe.location_m, dtype=float)
        if np.any(loc <= origin) or np.any(loc >= upper):
            raise ValueError('Probe must lie strictly inside domain bounds: ' + probe.id)
        probe_coords[probe.id] = loc
    seen_pairs: set[str] = set()
    for pair in bundle.pressure_pairs:
        if pair.id in seen_pairs:
            raise ValueError('Duplicate pressure pair id: ' + pair.id)
        seen_pairs.add(pair.id)
        for pid in (pair.a_probe_id, pair.b_probe_id):
            if pid not in probe_coords:
                raise ValueError('Pressure pair references unknown probe id: ' + pair.id)
        if float(np.linalg.norm(probe_coords[pair.b_probe_id] - probe_coords[pair.a_probe_id])) <= 1e-12:
            raise ValueError('Pressure pair probes must be distinct locations: ' + pair.id)

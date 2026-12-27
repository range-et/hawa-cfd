def _collect_openfoam_probes(cdir: Path, bundle: Dict[str, Any]) -> Tuple[float, float, Dict[str, Any], Dict[str, Any]]:
    probe_dirs = list((cdir / 'postProcessing' / 'probes').glob('*'))
    if not probe_dirs:
        raise RuntimeError('OpenFOAM postProcess did not write probe files for p and U')
    times = [float(path.name) for path in probe_dirs]
    if not all(math.isfinite(t) for t in times):
        raise ValueError('Non-finite OpenFOAM probe directory time')
    latest = probe_dirs[int(np.argmax(times))]
    if not (latest / 'p').is_file() or not (latest / 'U').is_file():
        raise RuntimeError('OpenFOAM postProcess did not write matching probe files for p and U')
    count = len(bundle['probes'])
    t_p, p_kin_vals = parse_probes_scalar((latest / 'p').read_text(encoding='utf-8'), count)
    t_u, u_vals = parse_probes_vector((latest / 'U').read_text(encoding='utf-8'), count)
    if t_p != t_u:
        raise ValueError('OpenFOAM pressure and velocity sample times do not match')
    rho = float(bundle['density_kg_m3'])
    probes_out = {
        probe['id']: {
            'location_m': list(probe['location_m']),
            'velocity_m_s': u_vec,
            'pressure_kinematic_m2_s2': p_kin,
            'pressure_pa': p_kin * rho
        }
        for probe, p_kin, u_vec in zip(bundle['probes'], p_kin_vals, u_vals)
    }
    return t_u, t_p, probes_out, _pressure_pairs_from_probes(bundle, probes_out)

def compare_method_probes(velocities_a: Any, velocities_b: Any, pressures_a: Any, pressures_b: Any, velocity_rel_tol: Any = 0.05, pressure_abs_tol: Any = 1.0) -> Dict[str, Any]:
    # Validate tolerances
    if isinstance(velocity_rel_tol, bool) or not isinstance(velocity_rel_tol, (int, float)) or not math.isfinite(velocity_rel_tol) or velocity_rel_tol <= 0:
        raise ValueError('Invalid comparison tolerances')
    if isinstance(pressure_abs_tol, bool) or not isinstance(pressure_abs_tol, (int, float)) or not math.isfinite(pressure_abs_tol) or pressure_abs_tol < 0:
        raise ValueError('Invalid comparison tolerances')

    # Convert to numpy arrays
    va = np.asarray(velocities_a, dtype=np.float64)
    vb = np.asarray(velocities_b, dtype=np.float64)
    pa = np.asarray(pressures_a, dtype=np.float64)
    pb = np.asarray(pressures_b, dtype=np.float64)

    # Validate shapes and finiteness
    if va.shape != vb.shape or va.shape != (len(pa), 3) or pa.shape != pb.shape or pa.ndim != 1:
        raise ValueError('Probe arrays must be finite with matching shapes (N, 3) and (N,)')
    if not (np.all(np.isfinite(va)) and np.all(np.isfinite(vb)) and np.all(np.isfinite(pa)) and np.all(np.isfinite(pb))):
        raise ValueError('Probe arrays must be finite with matching shapes (N, 3) and (N,)')

    N = len(pa)
    if N < 1:
        raise ValueError('Probe arrays must be finite with matching shapes (N, 3) and (N,)')

    # Compute metrics
    u_l2_rel = float(np.linalg.norm(va - vb) / max(float(np.linalg.norm(vb)), 1e-12))
    dp_linf = float(np.max(np.abs(pa - pb)))

    # Determine pass/fail
    passed = bool(u_l2_rel <= float(velocity_rel_tol) and dp_linf <= float(pressure_abs_tol))

    return {'passed': passed, 'u_l2_rel': u_l2_rel, 'dp_linf': dp_linf, 'probe_count': int(N)}

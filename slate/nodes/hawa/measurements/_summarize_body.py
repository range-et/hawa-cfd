def _summarize_body(req: Any, body: Any, parsed: Any) -> Dict[str, Any]:
    history = [s for s in parsed if s.body_id == body.body_id]
    if len(history) > 100000:
        raise ValueError('Body history exceeds 100000 samples')
    times = np.asarray([s.time_s for s in history])
    steps = np.asarray([s.step for s in history])
    if np.any(np.diff(times) <= 0) or np.any(np.diff(steps) <= 0):
        raise ValueError('Body samples must strictly increase in step and time')
    window = req.window
    selected = [
        s for s in history
        if (s.time_s >= window.start_s or np.isclose(s.time_s, window.start_s, rtol=1e-9, atol=1e-12)) and
           (s.time_s <= window.end_s or np.isclose(s.time_s, window.end_s, rtol=1e-9, atol=1e-12))
    ]
    if len(selected) < window.minimum_samples:
        raise ValueError('Insufficient measurement samples')
    times = np.asarray([s.time_s for s in selected])
    if not np.allclose(times[[0, -1]], [window.start_s, window.end_s], rtol=1e-9, atol=1e-12):
        raise ValueError('Measurement window endpoints are not covered')
    if not np.allclose(np.diff(times), np.diff(times)[0], rtol=1e-9, atol=1e-12):
        raise ValueError('Measurement samples require uniform time spacing')
    if any(not s.valid or s.quality == 'rejected' for s in selected):
        raise ValueError('Invalid or rejected samples cannot produce usable coefficients')
    forces = np.asarray([s.force_world_n for s in selected])
    moments = np.asarray([s.torque_world_nm for s in selected])
    rows = [coefficients(req, f, m) for f, m in zip(forces, moments)]
    coeffs = np.asarray([[row['CD'], row['CY'], row['CL']] for row in rows])
    split = len(selected) // 2
    drift = float(np.max(np.abs(coeffs[:split].mean(0) - coeffs[split:].mean(0))))
    stable = drift <= window.stationarity_absolute_coefficient_tolerance
    return dict(
        body_id=body.body_id,
        count=len(selected),
        duration_s=float(times[-1] - times[0]),
        mean=coefficients(req, forces.mean(0), moments.mean(0)),
        force_mean_world_n=forces.mean(0).tolist(),
        force_std_world_n=forces.std(0).tolist(),
        torque_mean_world_nm=moments.mean(0).tolist(),
        torque_std_world_nm=moments.std(0).tolist(),
        coefficient_std={k: float(np.std([row[k] for row in rows])) for k in ('CD','CY','CL','Cm')},
        stationarity=dict(passed=stable, absolute_coefficient_change=drift, tolerance=window.stationarity_absolute_coefficient_tolerance),
        usable=stable and all(s.quality == 'accepted' for s in selected),
        quality='warning' if any(s.quality == 'warning' for s in selected) else 'accepted'
    )

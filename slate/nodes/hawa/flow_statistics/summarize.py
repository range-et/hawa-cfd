def summarize(times: Any, velocity: Any, pressure: Any) -> Dict[str, Any]:
    import numpy as np
    t = np.asarray(times, float)
    u = np.asarray(velocity, float)
    p = np.asarray(pressure, float)
    if (t.ndim != 1 or len(t) < 4 or not np.isfinite(t).all() or
        u.ndim != 3 or u.shape[0] != len(t) or u.shape[-1] != 3 or
        u.shape[1] < 1 or p.shape != u.shape[:2] or
        not np.isfinite(u).all() or not np.isfinite(p).all() or
        np.any(np.diff(t) <= 0)):
        raise ValueError('Statistics need at least four finite increasing samples and matching probe arrays')
    dt = np.diff(t)
    if not np.allclose(dt, dt.mean(), rtol=1e-5, atol=1e-10):
        raise ValueError('Statistics require uniformly timed frames; select a window excluding a shorter final interval')
    mean = u.mean(0)
    fluct = u - mean
    cov = np.einsum('tpi,tpj->pij', fluct, fluct) / len(t)
    variance = np.diagonal(cov, axis1=1, axis2=2)
    half = len(t) // 2
    scale = max(float(np.linalg.norm(mean)), 1e-12)
    drift = float(np.linalg.norm(u[half:].mean(0) - u[:half].mean(0)) / scale)
    blocks, ci = _block_ci(u)
    window = np.hanning(len(t))
    spectrum = np.abs(np.fft.rfft(fluct * window[:, None, None], axis=0)) ** 2 * dt.mean() / np.dot(window, window)
    if len(t) % 2 == 0:
        spectrum[1:-1] *= 2
    else:
        spectrum[1:] *= 2
    frequencies = np.fft.rfftfreq(len(t), dt.mean())
    integral = _autocorrelation_integral(fluct, float(dt.mean()))
    warnings = []
    if len(t) < 64:
        warnings.append('Fewer than 64 snapshots; turbulence statistics and uncertainty are poorly sampled')
    if drift > 0.05:
        warnings.append('First/second-half mean change exceeds 5%; increase spin-up or averaging')
    if blocks < 8:
        warnings.append('Fewer than eight time blocks for the approximate 95% mean interval')
    if np.any(integral > 0.0) and t[-1] - t[0] < 20.0 * float(integral.max()):
        warnings.append('Window shorter than 20 estimated integral times')
    status = 'sampling-checks-met' if not warnings else 'insufficient-statistical-evidence'
    return {
        'samples': len(t),
        'duration_seconds': float(t[-1] - t[0]),
        'frame_interval_seconds': float(dt.mean()),
        'mean_velocity': mean.tolist(),
        'mean_pressure': p.mean(0).tolist(),
        'reynolds_covariance': cov.tolist(),
        'resolved_tke': (0.5 * variance.sum(1)).tolist(),
        'rms_velocity': np.sqrt(np.maximum(variance, 0.0)).tolist(),
        'mean_velocity_95_half_width': ci.tolist() if ci is not None else None,
        'integral_time_seconds': integral.tolist(),
        'frequency_hz': frequencies.tolist(),
        'velocity_psd': spectrum.tolist(),
        'stationarity_relative_change': drift,
        'blocks': blocks,
        'warnings': warnings,
        'status': status,
        'scope': 'Resolved probe statistics; block interval is approximate and does not include grid or model error'
    }

def strouhal_and_drag(times: Any, drag_force: Any, lift_force: Any, rho: Any, u_inf: Any, diameter: Any, span: Any = 1.0) -> Dict[str, float]:
    # Validate rho, u_inf, diameter, span
    for param in [rho, u_inf, diameter, span]:
        if isinstance(param, bool) or not (isinstance(param, (int, float)) and math.isfinite(param) and param > 0):
            raise ValueError('rho, u_inf, diameter, and span must be positive finite numbers')
    
    # Convert to numpy arrays
    t = np.asarray(times, dtype=np.float64)
    fd = np.asarray(drag_force, dtype=np.float64)
    fl = np.asarray(lift_force, dtype=np.float64)
    
    # Validate arrays
    if t.ndim != 1 or fd.ndim != 1 or fl.ndim != 1 or not (len(t) == len(fd) == len(fl) >= 8):
        raise ValueError('times, drag_force, and lift_force must be finite 1D arrays of equal length >= 8')
    if not (np.all(np.isfinite(t)) and np.all(np.isfinite(fd)) and np.all(np.isfinite(fl))):
        raise ValueError('times, drag_force, and lift_force must be finite 1D arrays of equal length >= 8')
    
    # Check uniform sampling
    dt = np.diff(t)
    if not (np.all(dt > 0) and np.allclose(dt, dt[0], rtol=1e-3, atol=1e-12)):
        raise ValueError('times must be strictly increasing and uniformly sampled')
    
    # Compute dynamic pressure
    q_dyn = 0.5 * float(rho) * (float(u_inf) ** 2) * float(diameter) * float(span)
    
    # Compute cd_mean and cl_rms
    cd_mean = float(np.mean(fd) / q_dyn)
    cl_mean = np.mean(fl)
    cl_rms = float(np.sqrt(np.mean((fl - cl_mean) ** 2)) / q_dyn)
    
    # Compute shedding frequency using Hann-windowed rfft
    dt_mean = float(np.mean(dt))
    freqs = np.fft.rfftfreq(len(t), d=dt_mean)
    fl_centered = fl - cl_mean
    window = np.hanning(len(t))
    amp = np.abs(np.fft.rfft(fl_centered * window))
    
    if len(amp) > 1 and float(amp[1:].max()) > 0.0:
        peak_idx = int(np.argmax(amp[1:])) + 1
        freq_hz = float(freqs[peak_idx])
    else:
        freq_hz = 0.0
    
    # Compute Strouhal number
    strouhal = freq_hz * float(diameter) / float(u_inf)
    
    return {
        'cd_mean': cd_mean,
        'cl_rms': cl_rms,
        'frequency_hz': freq_hz,
        'strouhal': strouhal
    }

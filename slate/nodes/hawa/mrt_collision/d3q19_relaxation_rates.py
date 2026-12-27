def d3q19_relaxation_rates(tau: Any, s_e: Any = 1.19, s_eps: Any = 1.4, s_q: Any = 1.2, s_pi: Any = 1.4, s_m: Any = 1.98) -> np.ndarray:
    # Validate tau
    if isinstance(tau, bool) or not isinstance(tau, (int, float)) or not math.isfinite(tau) or tau <= 0.5:
        raise ValueError('MRT requires tau > 0.5')
    
    # Validate relaxation rates
    for name, val in [('s_e', s_e), ('s_eps', s_eps), ('s_q', s_q), ('s_pi', s_pi), ('s_m', s_m)]:
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or not (0.0 < val < 2.0):
            raise ValueError('MRT relaxation rates must be finite and in (0, 2)')
    
    s_nu = 1.0 / float(tau)
    
    return np.array([
        0.0, s_e, s_eps, 0.0, s_q, 0.0, s_q, 0.0, s_q,
        s_nu, s_pi, s_nu, s_pi, s_nu, s_nu, s_nu, s_m, s_m, s_m
    ], dtype=np.float64)

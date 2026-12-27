def scaling_report(dx: Any, speed: Any, viscosity: Any, mach: Any = 0.05) -> Dict[str, Any]:
    dx = _positive(dx, 'cell width')
    speed = _positive(speed, 'speed')
    viscosity = _positive(viscosity, 'viscosity')
    mach = _positive(mach, 'Mach')
    
    try:
        dt = mach * dx / (math.sqrt(3.0) * speed)
        margin = 3.0 * viscosity * dt / dx ** 2
    except (OverflowError, ZeroDivisionError):
        raise ValueError('Scaling parameters exceed numerical range') from None
    
    if not math.isfinite(dt) or not math.isfinite(margin) or dt <= 0.0 or margin <= 0.0:
        raise ValueError('Scaling parameters exceed numerical range')
    
    tau = 0.5 + margin
    if tau > np.finfo(np.float32).max:
        raise ValueError('Relaxation exceeds FP32 numerical range')
    
    tau32 = float(np.float32(tau))
    represented = tau32 - 0.5
    rel_err = abs(represented - margin) / margin if margin != 0.0 else 0.0
    
    return {
        "time_step_seconds": dt,
        "tau": tau,
        "tau_minus_half": margin,
        "tau_fp32": tau32,
        "tau_minus_half_fp32": represented,
        "relative_margin_rounding_error": rel_err,
        "fp32_rounds_to_half": tau32 == 0.5,
        "production_supported": tau > 0.500001 and mach <= 0.15,
        "policy": "hawa-fp32-relaxation-v1",
        "qualification": "scaling only; no turbulence or wall-model validation"
    }

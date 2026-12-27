def apply_sponge_relaxation(f: Any, feq_target: Any, sigma: Any) -> Any:
    f_t = f if isinstance(f, torch.Tensor) else torch.as_tensor(f, dtype=torch.float64)
    feq_t = feq_target.to(dtype=f_t.dtype, device=f_t.device) if isinstance(feq_target, torch.Tensor) else torch.as_tensor(feq_target, dtype=f_t.dtype, device=f_t.device)
    sig_t = sigma.to(dtype=f_t.dtype, device=f_t.device) if isinstance(sigma, torch.Tensor) else torch.as_tensor(sigma, dtype=f_t.dtype, device=f_t.device)
    
    if f_t.shape != feq_t.shape:
        raise ValueError('Incompatible sponge shapes or sigma outside [0, 1]')
    if sig_t.shape != f_t.shape[1:]:
        raise ValueError('Incompatible sponge shapes or sigma outside [0, 1]')
    if not (torch.isfinite(sig_t).all() and ((sig_t >= 0.0) & (sig_t <= 1.0)).all()):
        raise ValueError('Incompatible sponge shapes or sigma outside [0, 1]')
    
    return f_t - sig_t.unsqueeze(0) * (f_t - feq_t)

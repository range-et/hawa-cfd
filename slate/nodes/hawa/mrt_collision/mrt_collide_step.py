def mrt_collide_step(f: Any, feq: Any, m_mat: Any, m_inv: Any, rates: Any) -> Any:
    f = f if isinstance(f, torch.Tensor) else torch.as_tensor(f)
    feq = feq.to(dtype=f.dtype, device=f.device) if isinstance(feq, torch.Tensor) else torch.as_tensor(feq, dtype=f.dtype, device=f.device)
    m_mat = m_mat.to(dtype=f.dtype, device=f.device) if isinstance(m_mat, torch.Tensor) else torch.as_tensor(m_mat, dtype=f.dtype, device=f.device)
    m_inv = m_inv.to(dtype=f.dtype, device=f.device) if isinstance(m_inv, torch.Tensor) else torch.as_tensor(m_inv, dtype=f.dtype, device=f.device)
    rates = rates.to(dtype=f.dtype, device=f.device) if isinstance(rates, torch.Tensor) else torch.as_tensor(rates, dtype=f.dtype, device=f.device)

    df = f - feq
    dm = torch.einsum('ab,b...->a...', m_mat, df)
    dm_rel = torch.einsum('a,a...->a...', rates, dm)
    df_rel = torch.einsum('ab,b...->a...', m_inv, dm_rel)
    return f - df_rel

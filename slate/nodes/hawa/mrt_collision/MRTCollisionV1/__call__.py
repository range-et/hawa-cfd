def __call__(self, flow: Any) -> Any:
    rho = flow.rho()
    feq = flow.equilibrium(flow, rho, flow.u())
    
    key = (flow.f.device, flow.f.dtype)
    if key not in self._cache:
        e = flow.stencil.e
        m_mat, m_inv = d3q19_mrt_matrix(e)
        m_mat_t = torch.as_tensor(m_mat, device=flow.f.device, dtype=flow.f.dtype)
        m_inv_t = torch.as_tensor(m_inv, device=flow.f.device, dtype=flow.f.dtype)
        rates_t = torch.as_tensor(self.rates_np, device=flow.f.device, dtype=flow.f.dtype)
        self._cache[key] = (m_mat_t, m_inv_t, rates_t)
    
    m_mat, m_inv, rates = self._cache[key]
    return mrt_collide_step(flow.f, feq, m_mat, m_inv, rates)

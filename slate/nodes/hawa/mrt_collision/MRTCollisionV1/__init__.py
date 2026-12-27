def __init__(self, tau: Any, s_e: Any = 1.19, s_eps: Any = 1.4, s_q: Any = 1.2, s_pi: Any = 1.4, s_m: Any = 1.98) -> None:
    self.rates_np = d3q19_relaxation_rates(tau, s_e, s_eps, s_q, s_pi, s_m)
    self.tau = float(tau)
    self._cache = {}

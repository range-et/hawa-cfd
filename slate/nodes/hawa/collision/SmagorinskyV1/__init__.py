def __init__(self, tau: float, smagorinsky_constant: float = 0.17) -> None:
    if not math.isfinite(tau) or tau <= 0.5:
        raise ValueError('Smagorinsky requires tau > 0.5')
    if not math.isfinite(smagorinsky_constant) or smagorinsky_constant < 0:
        raise ValueError('Smagorinsky constant must be finite and nonnegative')
    self.tau = tau
    self.constant = smagorinsky_constant
    self.tau_eff = tau

def __post_init__(self) -> None:
    if not isinstance(self.size, int) or isinstance(self.size, bool) or self.size < 16:
        raise ValueError('size must be an integer >= 16')
    if not math.isfinite(self.tau) or self.tau <= 0.5:
        raise ValueError('tau must be finite and > 0.5')
    if not math.isfinite(self.speed) or not (0.0 < self.speed <= 0.08):
        raise ValueError('speed must be in (0, 0.08] lattice units')

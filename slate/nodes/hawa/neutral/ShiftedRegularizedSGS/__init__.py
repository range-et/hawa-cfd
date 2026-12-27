def __init__(self, margin: Any, cs: Any = 0.17, acceleration: Any = (0.0, 0.0, 0.0)) -> None:
    self.margin = _positive(margin, 'relaxation margin')
    self.cs = float(cs)
    if not math.isfinite(self.cs) or not 0 <= self.cs <= 0.3:
        raise ValueError('Invalid Cs')
    self.acceleration = acceleration
    self.Q = None

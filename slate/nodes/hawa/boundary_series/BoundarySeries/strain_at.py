def strain_at(self, time: Any) -> Any:
    self.at(time)
    if self.strain is None:
        return None
    w = (time - self.times[self.cached]) / (self.times[self.cached + 1] - self.times[self.cached])
    return self.strain[0] * (1.0 - w) + self.strain[1] * w

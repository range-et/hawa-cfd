def reset(self, iteration: int = 0) -> None:
    self.history.clear()
    self.transition_mass = 0.0
    self.update(iteration * self.dt, False)

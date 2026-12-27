@torch.no_grad()
def advance(self, steps: int) -> LettuceSimulation:
    if not isinstance(steps, int) or isinstance(steps, bool) or steps < 0:
        raise ValueError('steps must be a nonnegative integer')
    
    self.backend.synchronize()
    start = time.perf_counter()
    self.simulation(steps)
    self.backend.synchronize()
    self.elapsed_seconds += time.perf_counter() - start
    return self

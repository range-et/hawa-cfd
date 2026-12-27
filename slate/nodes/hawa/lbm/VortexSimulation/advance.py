@torch.no_grad()
def advance(self, steps: int) -> VortexSimulation:
    if not (isinstance(steps, int) and not isinstance(steps, bool) and steps >= 0):
        raise ValueError('steps must be a nonnegative integer')
    
    self.backend.synchronize()
    start = time.perf_counter()
    
    for _ in range(steps):
        rho, u = self.fields()
        self.f.add_((self._equilibrium(rho, u) - self.f) / self.config.tau)
        
        for q, (cx, cy) in enumerate(VELOCITIES):
            self._next[q].copy_(torch.roll(self.f[q], (cy, cx), (0, 1)))
        
        self.f, self._next = self._next, self.f
        self.iteration += 1
    
    self.backend.synchronize()
    self.elapsed_seconds += time.perf_counter() - start
    return self

@torch.no_grad()
def advance(self, steps: Any) -> None:
    if type(steps) is not int or steps < 0:
        raise ValueError('Steps must be a nonnegative integer')
    remaining = steps
    while remaining:
        with self.lock:
            n = min(remaining, 5 - self.flow.i % 5)
            if self.spec.get('boundary_field') and float(self.flow.units.convert_time_to_pu(self.flow.i + n)) > self.spec['boundary_field']['end_time'] + 1e-10:
                raise ValueError('Boundary time coverage exhausted; capture a longer parent recording')
            self.solver(n)
            import hawa.quality as _quality
            self.quality = _quality.assess(self)
            remaining -= n
            self.backend.synchronize()
            if not bool(torch.isfinite(self.flow.f).all().cpu()) or not bool((self.flow.rho() > 0.0).all().cpu()):
                raise RuntimeError('Simulation became unstable; revise physics, grid or boundaries')
            if self.flow.i % 5 == 0 and not hasattr(self.solver, 'moving'):
                self.samples += 1
                for name, value in (('mean_u', self.flow.u_pu), ('mean_p', self.flow.p_pu), ('mean_rho', self.flow.rho_pu)):
                    old = getattr(self, name, None)
                    setattr(self, name, value.detach().clone()) if old is None else old.add_((value.detach() - old) / self.samples)
            self.relative_mass_change = (float(self.flow.rho().sum().cpu()) - self.initial_mass) / self.initial_mass
            self.updated = time.time()

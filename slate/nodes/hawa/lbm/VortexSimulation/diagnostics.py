@torch.no_grad()
def diagnostics(self) -> Dict[str, Any]:
    rho, u = self.fields()
    nu = (self.config.tau - 0.5) / 3.0
    decay = math.exp(-2.0 * nu * (2.0 * math.pi / self.config.size) ** 2 * self.iteration)
    expected = self.initial_u * decay
    mass = float(rho.sum().cpu())
    error = float(torch.sqrt(((u - expected) ** 2).sum() / (expected ** 2).sum()).cpu())
    finite = bool(torch.isfinite(self.f).all().cpu())
    positive_density = bool((rho > 0).all().cpu())
    speed = torch.sqrt((u * u).sum(dim=0))
    max_speed = float(speed.max().cpu())
    energy = float((0.5 * (u * u).sum(dim=0)).mean().cpu())
    mass_drift = abs(mass - self.initial_mass) / self.initial_mass
    return {
        'backend': self.backend.info(),
        'size': self.config.size,
        'steps': self.iteration,
        'tau': self.config.tau,
        'viscosity_lattice': nu,
        'precision': 'float32',
        'finite': finite,
        'positive_density': positive_density,
        'relative_mass_drift': mass_drift,
        'velocity_relative_l2_error': error,
        'max_speed_lattice': max_speed,
        'max_mach': max_speed * math.sqrt(3),
        'mean_kinetic_energy': energy,
        'expected_mean_kinetic_energy': self.config.speed ** 2 / 4 * decay ** 2,
        'advance_seconds': self.elapsed_seconds,
        'mlups': self.iteration * self.config.size ** 2 / max(self.elapsed_seconds, 1e-12) / 1e6,
        'passed': finite and positive_density and mass_drift < 1e-4 and error < 0.05
    }

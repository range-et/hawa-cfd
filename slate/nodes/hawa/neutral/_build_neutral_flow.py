def _build_neutral_flow(spec: Dict[str, Any], ctx: Any, imported: Any, accel: np.ndarray, dt: float) -> Any:
    import hawa.plugin as _plugin

    class NeutralFlow(_plugin.WindFlow):
        def __init__(self):
            super().__init__(ctx, spec)
            self.equilibrium = ShiftedEquilibrium()
            self.initialize()

        def rho(self, f=None):
            return 1 + (self.f if f is None else f).sum(0, keepdim=True)

        @property
        def p_pu(self):
            scale = self.units.convert_density_lu_to_pressure_pu(2.0) - self.units.convert_density_lu_to_pressure_pu(1.0)
            return self.f.sum(0, keepdim=True) * scale

        @property
        def u_pu(self):
            correction = self.context.convert_to_tensor(accel * 0.5 * dt)[:, None, None, None]
            return (self.units.convert_velocity_to_pu(self.u()) + correction) * (~self.solid)[None]

        def initial_pu(self):
            if imported is not None:
                return (self.context.convert_to_tensor(imported['initial_pressure'][None]), 
                        self.context.convert_to_tensor(imported['initial_velocity']))
            c = spec['neutral_precursor']
            n = spec['shape']
            dx = spec['dx']
            v = neutral_profile((np.arange(n[2]) + 0.5) * dx, 
                                np.asarray(c.get('direction', [1.0, 0.0, 0.0])) * spec['speed'],
                                c['reference_height_m'], c['roughness_length_m'])
            u = self.context.convert_to_tensor(v.T[:, None, None, :]).expand(3, *n).clone()
            x = torch.arange(n[0], device=self.context.device, dtype=self.context.dtype) * 2 * math.pi / n[0]
            y = torch.arange(n[1], device=self.context.device, dtype=self.context.dtype) * 2 * math.pi / n[1]
            z = (torch.arange(n[2], device=self.context.device, dtype=self.context.dtype) + 0.5) * math.pi / n[2]
            amp = c.get('perturbation_fraction', 0.02) * spec['speed']
            u[0] += amp * torch.sin(x)[:, None, None] * torch.cos(y)[None, :, None] * torch.sin(z)[None, None, :]
            u[1] -= amp * (n[1] / n[0]) * torch.cos(x)[:, None, None] * torch.sin(y)[None, :, None] * torch.sin(z)[None, None, :]
            u -= self.context.convert_to_tensor(accel * 0.5 * dt)[:, None, None, None]
            u[:, self.solid] = 0
            return self.context.zero_tensor([1, *n]), u

        @property
        def post_boundaries(self):
            return []

    return NeutralFlow()

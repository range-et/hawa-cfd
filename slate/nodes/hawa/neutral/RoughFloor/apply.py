def apply(self) -> None:
    f = self.f
    corrections, applied = self._wall_corrections(f)
    for side, sign in ((0, -1), (-1, 1)):
        source = self.saved[0 if side == 0 else 1]
        for q, e in enumerate(self.e):
            if e[2] != sign:
                continue
            reflect = e.copy()
            reflect[2] *= -1
            r = int(np.flatnonzero(np.all(self.e == reflect, axis=1))[0])
            value = torch.roll(source[q], (int(e[0]), int(e[1])), (0, 1))
            if side == 0:
                if hasattr(self, 'link_masks'):
                    value = value + corrections.get(r, 0)
                else:
                    value = value + 0.5 * (e[0] * self.impulse[0] + e[1] * self.impulse[1])
            if hasattr(self, 'link_masks'):
                mask = self.link_masks[0 if side == 0 else 1][r]
                f.f[r, :, :, side] = torch.where(mask, value, f.f[r, :, :, side])
            else:
                f.f[r, :, :, side] = value
    exchanges = []
    for side, sign, saved in ((0, -1, self.saved[0]), (-1, 1, self.saved[1])):
        outgoing = [q for q, e in enumerate(self.e) if e[2] == sign]
        incoming = [q for q, e in enumerate(self.e) if e[2] == -sign]
        exchanges.append(float((f.f[incoming, :, :, side].sum() - saved[outgoing].sum()).detach().cpu()))
    density_ref = f.spec.get('density', 1.225)
    velocity_scale = float(f.units.convert_velocity_to_pu(1.0))
    traction = applied * density_ref * velocity_scale ** 2
    self.report = {
        'method': 'halfway-specular-stress-v1',
        'mean_traction_on_fluid_pa': traction.mean((1, 2)).detach().cpu().tolist(),
        'wall_impulse_lu': applied.sum((1, 2)).detach().cpu().tolist(),
        'wall_mass_exchange_lu': None if hasattr(self, 'link_masks') else exchanges,
        'sample_height_m': (self.sample + 0.5) * f.spec['dx'],
        'atmospheric_validation': False
    }

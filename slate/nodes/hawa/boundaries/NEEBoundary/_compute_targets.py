def _compute_targets(self, f: Any, rho: torch.Tensor, u: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, int]:
    target_rho = rho.clone()
    target_u = u.clone()
    reversed_nodes = 0
    if self.mapped is not None:
        self.mapped(f)
        physical = self.mapped.velocity[:, 0]
    for face, c in enumerate(self.plan['conditions']):
        mask = self.select[face]
        kind = c['type']
        if kind in ('velocity', 'wall'):
            v = self.velocity[face]
            if c.get('profile') == 'mapped':
                v = f.units.convert_velocity_to_lu(
                    physical[:, self.mapped_coords[0], self.mapped_coords[1]]
                )
            target_u[:, mask] = v
        elif kind == 'slip':
            target_u[face // 2, mask] = 0
        elif kind == 'pressure':
            target_rho[:, mask] = self.rho[face]
        elif kind == 'open':
            inward = u[face // 2, mask] * (1 if face % 2 else -1) < 0
            reversed_nodes += int(inward.sum().cpu())
            target_u[:, mask] = torch.where(
                inward[None], self.velocity[face], u[:, mask]
            )
            target_rho[:, mask] = torch.where(
                inward[None],
                rho[:, mask],
                torch.full_like(rho[:, mask], self.rho[face])
            )
    return target_rho, target_u, reversed_nodes

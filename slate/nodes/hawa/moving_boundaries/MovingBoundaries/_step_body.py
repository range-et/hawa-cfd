def _step_body(self, k: int, sdf: torch.Tensor, mask: torch.Tensor, state: Dict[str, Any], post: torch.Tensor, rho: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor, List[Tuple[int, torch.Tensor, torch.Tensor]]]:
    f = self.flow
    force = self.impulses[k].clone()
    torque = self.impulse_torques[k].clone()
    corrections: List[Tuple[int, torch.Tensor, torch.Tensor]] = []
    gap = torch.zeros((), dtype=torch.bool, device=f.context.device)
    
    for direction, e in enumerate(f.stencil.e):
        if direction == 0:
            continue
        e = tuple(int(x) for x in e)
        op = int(f.stencil.opposite[direction])
        link = (~f.solid) & torch.roll(mask, tuple(-x for x in e), (0, 1, 2))
        ahead = torch.roll(sdf, tuple(-x for x in e), (0, 1, 2))
        q = torch.clamp(sdf[link] / (sdf[link] - ahead[link]), 1e-4, 1.0)
        behind = torch.roll(f.solid, e, (0, 1, 2))[link]
        gap |= ((q < 0.5) & behind).any()
        
        incoming = post[direction][link]
        opposite = post[op][link]
        back = torch.roll(post[direction], e, (0, 1, 2))[link]
        ev = self.tensor(e)
        position = self.points[link] + q[:, None] * ev * self.dx
        wall = self.velocity(state, position) * self.dt / self.dx
        dot = (wall * ev).sum(-1)
        w = float(f.stencil.w[direction])
        reflected = moving_reflection(incoming, opposite, back, q, rho[link], dot, w)
        transfer = (incoming + reflected)[:, None] * ev + (reflected - incoming)[:, None] * wall
        force += transfer.sum(0)
        torque += torch.linalg.cross((position - self.tensor(state['pivot'])) / self.dx, transfer, dim=-1).sum(0)
        corrections.append((op, link, reflected))
    
    return force, torque, gap, corrections

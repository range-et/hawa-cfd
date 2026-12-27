def moving_reflection(incoming: torch.Tensor, opposite: torch.Tensor, back: torch.Tensor, q: torch.Tensor, rho: torch.Tensor, wall_dot_e: torch.Tensor, weight: float) -> torch.Tensor:
    term1 = 2.0 * q * incoming + (1.0 - 2.0 * q) * back - 6.0 * weight * rho * wall_dot_e
    term2 = incoming / (2.0 * q) + (1.0 - 1.0 / (2.0 * q)) * opposite - 3.0 * weight * rho * wall_dot_e / q
    return torch.where(q < 0.5, term1, term2)

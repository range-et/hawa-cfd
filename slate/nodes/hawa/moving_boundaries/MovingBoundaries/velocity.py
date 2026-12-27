def velocity(self, state: Dict[str, Any], points: torch.Tensor) -> torch.Tensor:
    v = self.tensor(state['velocity'])
    omega = self.tensor(state['omega']).expand_as(points)
    pivot = self.tensor(state['pivot'])
    return v + torch.linalg.cross(omega, points - pivot, dim=-1)

@torch.no_grad()
def snapshot(self) -> Dict[str, Any]:
    rho, u = self.fields()
    return {
        'density': rho.cpu().numpy().copy(),
        'velocity': u.cpu().numpy().copy(),
        'iteration': self.iteration
    }

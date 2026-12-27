def snapshot(self) -> Dict[str, Any]:
    return {
        'populations': self.flow.f.detach().cpu().numpy().copy(),
        'density': self.flow.rho().detach().cpu().numpy().copy(),
        'velocity': self.flow.u().detach().cpu().numpy().copy(),
        'pressure': self.flow.p_pu.detach().cpu().numpy().copy(),
        'iteration': self.flow.i
    }

def fields(self, mean: Any = False, with_provenance: Any = False) -> Dict[str, Any]:
    if mean and hasattr(self.solver, 'moving'):
        raise ValueError('Moving fields require instantaneous snapshots; average body loads over cycles')
    with self.lock, torch.no_grad():
        u = self.mean_u if mean and self.mean_u is not None else self.flow.u_pu
        p = self.mean_p if mean and self.mean_u is not None else self.flow.p_pu
        r = self.mean_rho if mean and self.mean_u is not None else self.flow.rho_pu
        result = {
            'velocity': u.detach().cpu().numpy().copy(),
            'pressure': p[0].detach().cpu().numpy().copy(),
            'density': r[0].detach().cpu().numpy().copy()
        }
        if hasattr(self.flow, 'solid'):
            result['solid'] = self.flow.solid.detach().cpu().numpy().copy()
        nodes = boundary_nodes(self.solver, self.flow)
        if nodes is not None:
            result['boundary_nodes'] = nodes
        if with_provenance:
            result['snapshot'] = {
                'steps': int(self.flow.i),
                'session': self.id,
                'physical_time': float(self.flow.units.convert_time_to_pu(self.flow.i))
            }
        return result

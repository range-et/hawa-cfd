def _boundary_flux_and_backflow(session: Any, flow: Any, fluid: torch.Tensor, valid: bool) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    if not valid or not hasattr(flow, 'solid') or session.spec.get('neutral_precursor'):
        return (None, None)
    
    dx = float(flow.units.convert_length_to_pu(1))
    physical_u = flow.u_pu
    physical_rho = flow.rho_pu[0]
    rho = flow.rho()[0]
    
    faces = []
    for axis in range(3):
        for side in (0, -1):
            weights = torch.ones_like(rho.select(axis, 0))
            for a in range(2):
                edge = [slice(None)] * 2
                edge[a] = 0
                weights[tuple(edge)] *= 0.5
                edge[a] = -1
                weights[tuple(edge)] *= 0.5
            
            val = (physical_rho.select(axis, side) * physical_u[axis].select(axis, side) *
                   fluid.select(axis, side) * weights * dx ** 2).sum()
            faces.append(float(val) * (-1 if side == 0 else 1))
    
    types = session.spec.get('boundaries', ['inlet', 'outlet', 'periodic', 'periodic', 'wall', 'slip'])
    if session.spec.get('boundary_set'):
        types = [c['type'] for c in conditions(session.spec)]
    
    external = sum(v for v, k in zip(faces, types) if k != 'periodic')
    flux = {
        'outward_mass_kg_s': faces,
        'net_external_mass_kg_s': external,
        'periodic_pairs_excluded_from_net': True,
        'method': 'nodal trapezoidal face estimate; not a discrete conservation proof'
    }
    
    if session.spec.get('boundary_set'):
        backflow = {
            'incoming_nodes_by_face': [
                int(((physical_u[i // 2].select(i // 2, -1 if i % 2 else 0) * (1 if i % 2 else -1) < 0) &
                     fluid.select(i // 2, -1 if i % 2 else 0)).sum().cpu())
                for i in range(6)
            ],
            'face_order': ['x-', 'x+', 'y-', 'y+', 'z-', 'z+']
        }
    else:
        backflow = {
            'inlet_cells': int(((physical_u[0, 0] < 0) & fluid[0]).sum().cpu()),
            'outlet_cells': int(((physical_u[0, -1] < 0) & fluid[-1]).sum().cpu())
        }
    
    return (flux, backflow)

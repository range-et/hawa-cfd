def _make_refined_frame(flow: Any, spec: Dict[str, Any], solver: Any, lower: Any, upper: Any, covered: bool = False) -> Any:
    import hawa.plugin as _plugin
    import hawa.fields as _fields

    arrays = {
        'velocity': flow.u_pu.detach().cpu().numpy().copy(),
        'pressure': flow.p_pu[0].detach().cpu().numpy().copy(),
        'density': flow.rho_pu[0].detach().cpu().numpy().copy(),
        'solid': flow.solid.detach().cpu().numpy().copy()
    }

    if covered:
        arrays['solid'][tuple(slice(a + 1, b) for a, b in zip(lower, upper))] = True

    nodes = _plugin.boundary_nodes(solver, flow)
    if nodes is not None:
        arrays['boundary_nodes'] = nodes

    out = _fields.store(arrays, {
        'iteration': flow.i,
        'time': float(flow.units.convert_time_to_pu(flow.i)),
        'case': {**spec, 'physical_dx': float(flow.units.convert_length_to_pu(1))},
        'mean': False,
        'samples': 0
    })
    return out

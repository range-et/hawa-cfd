def make_solver(spec: Any, device: Any) -> Any:
    check_case(spec)
    backend = select_backend(device)
    context = lt.Context(backend.device, torch.float32, use_native=False)
    
    if spec.get('neutral_precursor'):
        import hawa.neutral as _neutral
        flow, solver = _neutral.make(spec, context)
    elif 'example' in spec:
        from hawa.cases import make_case
        flow, solver = make_case(spec['example'], context, spec.get('size'))
    else:
        flow = WindFlow(context, spec)
        from hawa.collision import SmagorinskyV1
        model = {
            'smagorinsky-v1': SmagorinskyV1,
            'bgk': lt.BGKCollision,
            'trt': lt.TRTCollision,
            'regularized': lt.RegularizedCollision,
            'smagorinsky': lt.SmagorinskyCollision
        }[spec.get('collision', 'regularized')]
        solver = lt.Simulation(flow, model(flow.units.relaxation_parameter_lu), [])
    
    if spec.get('boundary_field') and not spec.get('boundary_set'):
        from hawa.boundary_data import FieldInlet
        from hawa.step import coordinator
        inlet = next(b for b in solver.post_boundaries if isinstance(b, FieldInlet))
        def mapped_step():
            values = inlet(flow)
            flow.f[:, 0] = values[:, 0]
    
    if spec.get('wall_links'):
        from hawa.walls import install_interpolated_walls
        install_interpolated_walls(solver, spec['wall_links'])
    
    if spec.get('boundary_field') and not spec.get('boundary_set'):
        coordinator(solver).register('legacy-mapped-inlet', after_stream=mapped_step)
    
    if spec.get('boundary_set') and not spec.get('neutral_precursor'):
        from hawa.boundaries import compile_plan, NEEBoundary
        from hawa.step import coordinator
        solver.general_boundary = NEEBoundary(solver, compile_plan(spec))
        coordinator(solver).register('nee-boundaries', after_stream=solver.general_boundary.reconstruct)
    
    if spec.get('moving_bodies'):
        from hawa.moving_boundaries import MovingBoundaries
        solver.moving = MovingBoundaries(solver, spec)
    
    return backend, flow, solver

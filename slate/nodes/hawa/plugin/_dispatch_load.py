def _dispatch_load(session: Any, request: Any) -> Dict[str, Any]:
    session.pause()
    path = request['path']
    try:
        with np.load(path, allow_pickle=False) as data:
            populations, iteration, wall_reference, density, saved_quality = _validate_load_checkpoint(session, data)
            motion_history = json.loads(str(data['motion_history'])) if 'motion_history' in data else None
            transition_mass = float(data['transition_mass']) if 'transition_mass' in data else None
    except FileNotFoundError:
        raise FileNotFoundError(f"Checkpoint file not found: {path}")
    
    with session.lock:
        session.flow.f.copy_(session.flow.context.convert_to_tensor(populations))
        session.flow.i = int(iteration)
        
        if hasattr(session.solver, 'general_boundary'):
            session.solver.general_boundary.reset()
        if hasattr(session.solver, 'rough_floor'):
            session.solver.rough_floor.reset()
            if wall_reference.size:
                session.solver.rough_floor.filtered = session.flow.context.convert_to_tensor(wall_reference)
        if hasattr(session.solver, 'external_links'):
            session.solver.external_links.reset()
        if hasattr(session.solver, 'moving'):
            session.solver.moving.reset(int(iteration))
            if motion_history is not None:
                session.solver.moving.history.extend(motion_history)
            if transition_mass is not None:
                session.solver.moving.transition_mass = transition_mass
        
        session.mean_u = session.mean_p = session.mean_rho = None
        session.samples = 0
        session.relative_mass_change = (float(density.sum()) - session.initial_mass) / session.initial_mass
        session.error = None
        session.updated = time.time()
        session.state = 'paused'
        from hawa.quality import assess
        session.quality = saved_quality
        session.quality = assess(session)
    
    return session.status()

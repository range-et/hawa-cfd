def _dispatch_reset(session: Any) -> Dict[str, Any]:
    session.pause()
    with session.lock:
        session.flow.f.copy_(session.initial_f)
        session.flow.i = 0
        if hasattr(session.solver, 'moving'):
            session.solver.moving.reset()
        if hasattr(session.solver, 'general_boundary'):
            session.solver.general_boundary.reset()
        if hasattr(session.solver, 'rough_floor'):
            session.solver.rough_floor.reset()
            if session.initial_wall_velocity is not None:
                session.solver.rough_floor.filtered = session.initial_wall_velocity.clone()
        if hasattr(session.solver, 'external_links'):
            session.solver.external_links.reset()
        session.samples = 0
        session.relative_mass_change = 0.0
        session.mean_u = session.mean_p = session.mean_rho = None
        session.state = 'ready'
        session.error = None
        import hawa.quality as _quality
        session.quality = {}
        session.quality = _quality.assess(session)
    return session.status()

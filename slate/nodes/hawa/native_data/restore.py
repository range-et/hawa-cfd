def restore(session: Any, populations: np.ndarray, meta: Dict[str, Any], means: Dict[str, Any]) -> None:
    import hawa.quality as _quality
    if session.key != meta['case_hash'] or tuple(session.flow.f.shape) != populations.shape:
        raise ValueError('Restored session does not match archived case')
    with session.lock:
        session.flow.f.copy_(session.flow.context.convert_to_tensor(populations))
        session.flow.i = meta['iteration']
        session.target = meta['iteration']
        session.initial_mass = meta['initial_mass']
        session.samples = meta['samples']
        for name in ('mean_u', 'mean_p', 'mean_rho'):
            setattr(session, name, session.flow.context.convert_to_tensor(means[name]) if name in means else None)
        session.relative_mass_change = (float(session.flow.rho().sum().cpu()) - session.initial_mass) / session.initial_mass
        session.quality = _freeze_json(meta['quality'])
        session.quality = _quality.assess(session)
        session.state = 'paused'
        session.updated = time.time()

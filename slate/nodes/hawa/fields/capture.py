def capture(session: Any, mean: bool = False) -> Dict[str, Any]:
    with session.lock:
        arrays = session.fields(mean)
        meta = {
            'iteration': session.flow.i,
            'time': session.flow.units.convert_time_to_pu(session.flow.i),
            'case': {**session.spec, 'physical_dx': float(session.flow.units.convert_length_to_pu(1))},
            'mean': mean,
            'samples': session.samples,
            'quality': dict(session.quality)
        }
        if hasattr(session.solver, 'moving'):
            meta['motion'] = session.solver.moving.metadata()
        out = store(arrays, meta)
    return {'frame': out['frame'], **{k: v for k, v in out.items() if k != 'pressure'}}

def evaluate(session: Any, steps: int, window: int, reference_volume: float, checkpoint: Optional[Callable[[int], Any]] = None) -> Dict[str, Any]:
    if hasattr(session.solver, 'moving'):
        raise ValueError('Use cycle-based motion evaluation for moving bodies')
    if type(steps) is not int or not (2 <= steps <= 10000):
        raise ValueError('Evaluation steps must be an integer from 2 to 10000')
    if type(window) is not int or not (1 <= window < steps):
        raise ValueError('Averaging window must be positive and smaller than steps')
    if not (math.isfinite(reference_volume) and reference_volume > 0.0):
        raise ValueError('Reference volume must be finite and positive')
    if session.flow.i != 0 or not hasattr(session.flow, 'solid'):
        raise ValueError('Evaluate a fresh physical case with a closed obstacle')
    mask = session.flow.solid
    if not bool(mask.any().cpu()):
        raise ValueError('The hull contains no solid lattice sites; refine the grid')
    for axis in range(3):
        for side in (0, -1):
            if bool(mask.select(axis, side).any().cpu()):
                raise ValueError('The hull touches a domain face; enlarge the domain')
    if hasattr(session.solver, 'wall_history'):
        session.solver.wall_history = deque(maxlen=window)
        history = session.solver.wall_history
    else:
        mbb = MeasuredBounceBack(session.flow, mask, window)
        session.solver.post_boundaries[-1] = mbb
        history = mbb.history
    remaining = steps
    while remaining > 0:
        if session.stop.is_set():
            raise RuntimeError('Evaluation cancelled')
        chunk = min(5, remaining)
        if checkpoint is not None:
            checkpoint(session.flow.i)
        session.advance(chunk)
        remaining -= chunk
    if session.stop.is_set():
        raise RuntimeError('Evaluation cancelled')
    if checkpoint is not None:
        checkpoint(session.flow.i)
    session.state = 'completed'
    session.target = steps
    return _finalize_force_result(history, session, steps, window, reference_volume, mask)

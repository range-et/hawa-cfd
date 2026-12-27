def evaluate_motion(session: Any, request: Dict[str, Any], checkpoint: Callable[[int], Any]) -> Dict[str, Any]:
    r = check(MotionEvaluation, request, 'Motion evaluation')
    if not getattr(session.solver, 'moving', None):
        raise ValueError('Motion evaluation requires moving bodies')
    period, settle, cycles = r.period, r.settle_cycles, r.cycles
    for body in session.spec['moving_bodies']:
        m = body.get('motion', {})
        kind = m.get('type', 'fixed')
        rate = abs(m.get('rpm', 0.0)) / 60.0 if kind == 'rotation' else m.get('frequency', 0.0) if kind == 'oscillation' else 0.0
        if kind == 'translation' or (rate and (period * rate < 1.0 - 1e-7 or abs(period * rate - round(period * rate)) > 1e-7)):
            raise ValueError('Evaluation period must contain whole cycles of every motion')
        if m.get('ramp', 0.0) > settle * period:
            raise ValueError('Startup ramp must finish during settling cycles')
    dt = session.solver.moving.dt
    steps = int(math.ceil(period * (settle + cycles) / dt))
    if steps > 10000:
        raise ValueError('Motion evaluation exceeds 10000 steps; shorten cycles or revise scaling')
    for step in range(session.flow.i, steps, 5):
        checkpoint(step)
        session.advance(min(5, steps - step))
    checkpoint(steps)
    t_start = settle * period
    t_end = (settle + cycles) * period + dt * 1e-7
    history = [h for h in session.solver.moving.history if t_start < h['time'] <= t_end]
    if len(history) < 10:
        raise ValueError('Use at least ten samples in the measurement window')
    body_id = session.spec['moving_bodies'][0]['id'] if r.body_id is None else r.body_id
    metric = r.metric
    axis = r.axis
    values = []
    for h in history:
        load = next((v for v in h['loads'] if v['id'] == body_id), None)
        if load is None:
            raise ValueError('Unknown evaluation body ID')
        if metric == 'input_power':
            values.append(-load['power'])
        elif metric == 'power':
            values.append(load['power'])
        else:
            values.append(load[metric][axis])
    return dict(
        fitness=float(np.mean(values)),
        std=float(np.std(values)),
        samples=len(values),
        steps=steps,
        metric=metric,
        body_id=body_id,
        period=period,
        settle_cycles=settle,
        cycles=cycles,
        limits='Prescribed motion; minimize signed mean load. Check cycle and grid convergence.'
    )

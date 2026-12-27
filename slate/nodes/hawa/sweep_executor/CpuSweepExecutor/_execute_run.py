def _execute_run(self, run: Any, detail: Any) -> None:
    entry = run.entry
    if not run.checkpoint():
        return
    session = Session(entry['spec'], 'cpu')
    with run.condition:
        run.session = session
    detail['session'] = session.id
    cap = _Capture(session, entry)
    run._cap = cap
    matches = [i for i, boundary in enumerate(session.solver.post_boundaries)
               if isinstance(boundary, lt.BounceBackBoundary) and
               np.array_equal(boundary.make_no_collision_mask(session.flow.resolution, session.flow.context).cpu().numpy(),
                              session.flow.solid.cpu().numpy())]
    if len(matches) != 1:
        raise ValueError('Expected exactly one matching full-way obstacle boundary')
    session.solver.post_boundaries[matches[0]] = cap
    for _ in range(entry['steps']):
        if not run.checkpoint():
            break
        session.advance(1)
    with run.condition:
        cancelled = run.cancelled
    if not cancelled:
        try:
            summary = summarize(entry['request'], cap.load_samples)
        except ValueError as exc:
            with run.condition:
                run.state, run.reason = 'rejected', str(exc)
        else:
            detail['summary'] = summary
            selected = next(body for body in summary['bodies'] if body['body_id'] == entry['selected_body_id'])
            quality = session.quality['status'] if session.quality['status'] in ('warning', 'rejected') else selected['quality']
            with run.condition:
                run.result = dict(identity=deepcopy(entry['request']['identity']),
                                  quality=quality,
                                  window_valid=True,
                                  stationarity_passed=selected['stationarity']['passed'],
                                  coefficients={key: selected['mean'][key] for key in ('CL', 'CD')})
                run.state = 'completed'

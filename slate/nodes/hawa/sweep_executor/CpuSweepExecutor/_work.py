def _work(self, run: Any) -> None:
    cap = run._cap
    detail = dict(
        schema='hawa-cpu-sweep-result-1',
        candidate=deepcopy(run.entry['candidate']),
        identity=deepcopy(run.entry['request']['identity']),
        dtype='float32',
        device='cpu',
        phase=PHASE,
        load_samples=[],
        probe_samples=[],
        summary=None,
        last_field=None,
        quality=None,
        session=None
    )
    try:
        self._execute_run(run, detail)
    except Exception as exc:
        with run.condition:
            run.state, run.reason = 'failed', str(exc)
    finally:
        cap = run._cap
        run._cap = None
        if cap is not None:
            detail.update(
                load_samples=cap.load_samples,
                probe_samples=cap.probe_samples,
                last_field=cap.last_field,
                quality=cap.last_quality
            )
            cap.session = None
        with run.condition:
            if run.cancelled:
                run.state, run.reason, run.result = 'cancelled', 'Sweep cancelled', None
            detail.update(
                provenance=dict(
                    session=detail['session'],
                    phase=PHASE,
                    identity=deepcopy(run.entry['request']['identity'])
                ),
                state=run.state,
                reason=run.reason,
                final_quality=None if run.session is None else deepcopy(run.session.quality)
            )
            run.details = detail
            run.session = None
        with self._lock:
            self._results[(run.entry['candidate']['candidate_id'], run.generation)] = detail

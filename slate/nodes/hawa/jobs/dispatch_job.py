def dispatch_job(request: Any) -> Dict[str, Any]:
    if request['op'] == 'evaluate_submit':
        if request.get('kind') == 'refine':
            from hawa.refinement import check_refinement
            check_refinement(request)
        from hawa.admission import preflight_job
        preflight_job(request)
        payload = {k: v for k, v in request.items() if k != 'op'}
        if request.get('kind') == 'stationary_study':
            import hawa.stationary_study as _ss
            _ss.validate_submission(payload)
            job = _ss.StationaryStudyJob(payload)
        else:
            job = Job(payload)
        with LOCK:
            if len(JOBS) >= 32:
                raise ValueError('Close unused evaluation jobs before submitting more')
            JOBS[job.id] = job
        job.thread.start()
        return job.snapshot()
    with LOCK:
        if request['op'] == 'evaluate_control' and request.get('action') == 'close' and request['job'] not in JOBS:
            return {'closed': True}
        job = JOBS[request['job']]
    if request['op'] == 'evaluate_control':
        action = request['action']
        job.control(action)
        if action == 'close' and job.request.get('kind') == 'stationary_study':
            with LOCK:
                JOBS.pop(job.id, None)
    elif request['op'] != 'evaluate_poll' and request['op'] != 'evaluate_wait':
        raise ValueError('Unknown evaluation operation')
    if job.request.get('kind') == 'stationary_study':
        return job.snapshot(request.get('selected_candidate'))
    return job.snapshot()

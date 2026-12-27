def _work_session_job(self) -> None:
    if self.request.get('kind') == 'refine':
        from hawa.refinement import run_refined
        value = run_refined(self.request, self.checkpoint)
        with self.condition:
            if self.cancelled:
                raise Cancelled('Refinement cancelled')
            self.result = value
            self.steps = self.target
            self.state = 'completed'
        return

    imported = self.request.get('kind') == 'native_data_import'
    if imported:
        import hawa.native_data as _nd
        if set(self.request) - {'kind', 'path', 'device', 'context'}:
            raise ValueError('Unsupported native import options')
        caller = _nd.context(self.request.get('context', {}))
        populations, metadata, means = _nd.read_archive(self.request['path'], self.checkpoint)
        spec = metadata['case']
    else:
        spec = self.request['case']

    s = Session(spec, self.request.get('device', 'auto'))
    self.session = s
    self.checkpoint(0)

    if imported:
        _nd.restore(s, populations, metadata, means)
        self.target = s.flow.i
        self.checkpoint(self.target)
        value = {'case': metadata['case'], 'metadata': metadata, 'context': caller}
    elif self.request.get('kind') == 'create':
        value = {}
    elif self.request.get('kind') == 'motion_evaluate':
        from hawa.motion import evaluate_motion
        value = evaluate_motion(s, self.request, self.checkpoint)
        self.target = value['steps']
        s.target = self.target
        s.state = 'completed'
    elif self.request.get('kind') == 'record':
        import hawa.recording as _rec
        value = _rec.record(s, self.target, self.request.get('interval', 10), self.request['directory'], self.checkpoint)
    else:
        value = evaluate(s, self.target, self.request.get('window', 20), float(self.request['reference_volume']), checkpoint=self.checkpoint)

    with self.condition:
        if self.cancelled:
            raise Cancelled('Evaluation cancelled')
        with REGISTRY_LOCK:
            SESSIONS[s.id] = s
        value['status'] = s.status()
        self.result = value
        self.steps = self.target
        self.state = 'completed'

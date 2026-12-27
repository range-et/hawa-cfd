def start(self, candidate: Any, generation: Any) -> str:
    if type(generation) is not int or generation < 0:
        raise ValueError('Generation must be a nonnegative integer')
    import hawa.sweeps as _sweeps
    _sweeps.validate_candidates([candidate])
    with self._lock:
        entry = self._prepared.get(candidate['candidate_id'])
        if (entry is None or entry['candidate'] != candidate or
                entry['request']['identity']['generation'] != generation):
            raise ValueError('Candidate/generation does not match prepared inputs')
        key = (candidate['candidate_id'], generation)
        if key in self._seen or self._handles:
            raise ValueError('Close the current handle; each prepared generation runs only once')
        handle = uuid.uuid4().hex
        run = _Run(entry, generation)
        run.thread = threading.Thread(
            target=self._work, args=(run,), name='Hawa CPU sweep ' + handle[:8], daemon=True
        )
        self._handles[handle] = run
        try:
            run.thread.start()
        except Exception:
            del self._handles[handle]
            raise
        self._seen.add(key)
        return handle

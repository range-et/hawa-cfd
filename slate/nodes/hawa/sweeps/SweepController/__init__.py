def __init__(self, candidates: Any, executor: Any, generation: Any = 0) -> None:
    self._candidates = validate_candidates(candidates)
    if type(generation) is not int or generation < 0:
        raise ValueError('Generation must be a nonnegative integer')
    for method in ('start', 'poll', 'pause', 'resume', 'cancel', 'close'):
        if not callable(getattr(executor, method, None)):
            raise ValueError('Executor requires callable ' + method)
    self._executor = executor
    self.generation = generation
    self._mode = 'idle'
    self._active = None
    self._handle = None
    self._pending = None
    self._needs_cancel = False
    self._records = [
        dict(candidate=deepcopy(c), generation=generation, state='queued', reason='', result=None)
        for c in self._candidates
    ]
    self.cleanup_error = None

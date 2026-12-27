def __init__(self, prepared: Any) -> None:
    if not isinstance(prepared, dict) or not 1 <= len(prepared) <= 64:
        raise ValueError('Executor requires 1..64 prepared candidates')
    _budget(prepared)
    self._prepared = {key: _prepare(value) for key, value in prepared.items()}
    if any(key != value['candidate']['candidate_id'] for key, value in self._prepared.items()):
        raise ValueError('Prepared mapping keys must match candidate IDs')
    self._lock = threading.RLock()
    self._handles = {}
    self._closed = set()
    self._seen = set()
    self._results = {}

def _run(self, handle: str) -> Any:
    with self._lock:
        if handle not in self._handles:
            raise ValueError('Unknown or closed executor handle')
        return self._handles[handle]

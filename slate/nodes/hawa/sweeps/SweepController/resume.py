def resume(self) -> None:
    if self._mode != 'paused':
        return
    self._mode = 'running'
    if self._handle is not None and self._pending is None:
        self._control('resume')

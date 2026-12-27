def _stop(self, mode: str) -> None:
    if self._mode == 'disposed':
        return
    self._mode = mode
    for idx, rec in enumerate(self._records):
        if idx != self._active and rec['state'] == 'queued':
            rec.update(state='cancelled', reason='Sweep ' + mode)
    if self._handle is not None and self._pending is None:
        self._terminal('cancelled', 'Sweep ' + mode, cancel=True)

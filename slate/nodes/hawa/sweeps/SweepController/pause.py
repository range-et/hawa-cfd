def pause(self) -> None:
    if self._mode in ('cancelled', 'disposed'):
        return
    self._mode = 'paused'
    if self._handle is not None and self._pending is None:
        self._control('pause')

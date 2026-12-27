def _drain(self) -> None:
    if self._needs_cancel:
        try:
            self._executor.cancel(self._handle)
        except Exception as exc:
            self.cleanup_error = 'cancel failed: ' + str(exc)
            return
        self._needs_cancel = False

    try:
        closed = self._executor.close(self._handle)
        if closed is False:
            self.cleanup_error = 'cleanup pending'
            return
        if closed is not None and closed is not True:
            raise ValueError('close must return True, False or None')
    except Exception as exc:
        self.cleanup_error = 'close failed: ' + str(exc)
        return

    self._records[self._active] = self._pending
    self._handle = self._active = self._pending = None
    self.cleanup_error = None

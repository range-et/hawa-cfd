def _control(self, action: str) -> None:
    try:
        getattr(self._executor, action)(self._handle)
    except Exception as exc:
        self._terminal('failed', action + ' failed: ' + str(exc), cancel=True)

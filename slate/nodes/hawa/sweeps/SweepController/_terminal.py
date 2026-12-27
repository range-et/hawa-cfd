def _terminal(self, state: str, reason: str, result: Any = None, cancel: bool = False) -> None:
    self._pending = {
        'candidate': deepcopy(self._candidates[self._active]),
        'generation': self.generation,
        'state': state,
        'reason': reason,
        'result': deepcopy(result)
    }
    self._needs_cancel = cancel

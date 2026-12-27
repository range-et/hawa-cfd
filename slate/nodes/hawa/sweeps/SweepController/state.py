@property
def state(self) -> str:
    if self._mode in ('cancelled', 'disposed') and self._handle is not None:
        return 'draining'
    if all(r['state'] in ('completed', 'failed', 'cancelled', 'rejected') for r in self._records):
        return self._mode if self._mode in ('cancelled', 'disposed') else 'completed'
    return self._mode

def take_device(self, state: str = 'running') -> None:
    if not SHARE_DEVICE_LOCK:
        return
    while not MPS_LOCK.acquire(stop=lambda: self.paused or self.cancelled):
        self.checkpoint(self.steps, state)
    self.holds_device = True

def drop_device(self) -> bool:
    held, self.holds_device = self.holds_device, False
    if held:
        MPS_LOCK.release()
    return held

def __enter__(self) -> DeviceLock:
    self.acquire()
    return self

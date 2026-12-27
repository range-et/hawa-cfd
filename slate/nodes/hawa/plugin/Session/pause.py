def pause(self) -> None:
    self.stop.set()
    worker = self.thread
    if worker is not None and worker.is_alive():
        held = MPS_LOCK.suspend()
        try:
            worker.join(timeout=30)
        finally:
            MPS_LOCK.restore(held)
        if worker.is_alive():
            raise RuntimeError('Solver has not yet reached a cancellation boundary')

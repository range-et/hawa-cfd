def work(self) -> None:
    try:
        if self.request.get('kind') == 'query':
            self._work_query()
            return
        while not DEVICE_SLOT.acquire(timeout=0.05):
            self.checkpoint(self.steps, 'queued')
        try:
            self.checkpoint(0)
            self.take_device()
            self._work_session_job()
        finally:
            self.drop_device()
            DEVICE_SLOT.release()
    except Cancelled:
        with self.condition:
            self.state = 'cancelled'
    except Exception as exc:
        with self.condition:
            self.error = str(exc)
            self.state = 'failed'
    finally:
        self.drop_device()
        clean = False
        with self.condition:
            if (self.state != 'completed' or self.disposed) and not self.cleanup_pending:
                self.result = None
                self.cleanup_pending = True
                clean = True
        if clean:
            self.release_owned_session()

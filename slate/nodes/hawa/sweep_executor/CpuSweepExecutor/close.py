def close(self, handle: str) -> bool:
    with self._lock:
        if handle in self._closed:
            return True
        run = self._run(handle)
        if run.thread.is_alive():
            with run.condition:
                if run.state not in ('completed', 'failed', 'rejected', 'cancelled'):
                    run.cancelled = True
                    run.condition.notify_all()
            return False
        del self._handles[handle]
        self._closed.add(handle)
        return True

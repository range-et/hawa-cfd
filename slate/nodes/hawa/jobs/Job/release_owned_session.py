def release_owned_session(self) -> None:
    owned = self.session
    try:
        if owned is not None:
            if hasattr(owned, 'lifecycle'):
                with owned.lifecycle:
                    owned.release_requested = True
            if hasattr(owned, 'pause'):
                owned.pause()
            if hasattr(owned, 'release'):
                owned.release()
            with REGISTRY_LOCK:
                SESSIONS.pop(owned.id, None)
    except Exception as exc:
        if owned is not None:
            owned.error = str(exc)
            owned.state = 'failed'
        with self.condition:
            self.error = str(exc)
            self.state = 'failed'
            self.cleanup_pending = False
        return
    with self.condition:
        self.session = None
        self.cleanup_pending = False
        if self.disposed:
            with LOCK:
                JOBS.pop(self.id, None)

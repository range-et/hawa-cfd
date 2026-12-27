def audit(self) -> Dict[str, Any]:
    with self._lock:
        sessions = []
        for run in self._handles.values():
            with run.condition:
                if run.session is not None:
                    sessions.append(run.session.id)
        return {
            'handles': len(self._handles),
            'live_workers': sum(run.thread.is_alive() for run in self._handles.values()),
            'session_ids': sessions
        }

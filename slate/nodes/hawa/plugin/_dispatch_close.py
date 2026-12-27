def _dispatch_close(session: Any) -> Dict[str, Any]:
    try:
        with session.lifecycle:
            session.release_requested = True
            session.close_pending = True
        session.pause()
        session.release()
    except Exception:
        with session.lifecycle:
            session.close_pending = False
        raise
    with REGISTRY_LOCK:
        SESSIONS.pop(session.id, None)
    return {'closed': True}

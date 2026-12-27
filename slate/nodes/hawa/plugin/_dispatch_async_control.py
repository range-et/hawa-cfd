def _dispatch_async_control(session: Any, op: str) -> Dict[str, Any]:
    with session.lifecycle:
        if session.close_pending:
            return session.status()
        session.stop.set()
        if op == 'reset_async':
            session.state = 'resetting'
        elif session.thread is not None and session.thread.is_alive():
            session.state = 'pausing'
        else:
            session.state = 'paused'
        reply = session.status()
        if op == 'close_async':
            session.release_requested = True
            session.close_pending = True
        if op != 'pause_async':
            def finish():
                try:
                    dispatch({'op': 'close' if op == 'close_async' else 'reset', 'session': session.id})
                except Exception as exc:
                    with session.lifecycle:
                        session.error = str(exc)
                        session.state = 'failed'
                        session.close_pending = False
            try:
                threading.Thread(target=finish, name='Hawa control', daemon=True).start()
            except Exception:
                with session.lifecycle:
                    session.close_pending = False
                raise
        return reply

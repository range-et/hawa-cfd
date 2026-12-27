def dispatch_v06(request: Dict[str, Any]) -> Dict[str, Any]:
    """Dispatch a Hawa request with v0.6 collision creation and slice vector enrichment."""
    if not isinstance(request, dict) or "op" not in request:
        raise ValueError("Request must be a dict containing 'op'")
    op = request["op"]
    if op == "create_v06" or (
        op == "create" and isinstance(request.get("case"), dict) and request["case"].get("collision") in EXTENDED_COLLISIONS
    ):
        session = make_v06_session(request["case"], request.get("device", "auto"))
        with REGISTRY_LOCK:
            SESSIONS[session.id] = session
        return session.status()
    if op == "slice_v06":
        if "session_obj" in request:
            session = request["session_obj"]
            if not isinstance(session, Session):
                raise ValueError("slice_v06 'session_obj' must be a live Session")
            return slice_with_vectors(session, request)
        sid = request.get("session")
        if not isinstance(sid, str) or not sid:
            raise ValueError("slice_v06 requires a session ID in 'session' or a live Session in 'session_obj'")
        with REGISTRY_LOCK:
            if sid not in SESSIONS:
                raise KeyError(f"Unknown session: {sid}")
            session = SESSIONS[sid]
        return slice_with_vectors(session, request)
    return dispatch(request)

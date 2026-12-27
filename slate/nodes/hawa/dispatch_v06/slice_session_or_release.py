def slice_session_or_release(session: Session, request: Dict[str, Any]) -> Dict[str, Any]:
    """Sample a slice with vectors, releasing session if sampling fails."""
    try:
        return slice_with_vectors(session, request)
    except Exception:
        session.release()
        raise

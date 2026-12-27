def get(key: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    with LOCK:
        if key not in FRAMES:
            raise ValueError('Frame expired. Capture or load the frame again.')
        return FRAMES[key][:2]

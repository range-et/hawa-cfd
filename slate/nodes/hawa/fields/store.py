def store(arrays: Dict[str, Any], meta: Dict[str, Any]) -> Dict[str, Any]:
    size = validate(arrays, meta)
    for a in arrays.values():
        a.setflags(write=False)
    key = str(uuid.uuid4())
    with LOCK:
        while FRAMES and (len(FRAMES) >= 16 or size + sum(v[2] for v in FRAMES.values()) > MAX_BYTES):
            FRAMES.popitem(last=False)
        FRAMES[key] = (arrays, meta, size)
    return {'frame': key, **meta}

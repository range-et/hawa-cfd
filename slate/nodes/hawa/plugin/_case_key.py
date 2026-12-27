def _case_key(spec: Any) -> str:
    return hashlib.sha256(canonical(spec).encode()).hexdigest()

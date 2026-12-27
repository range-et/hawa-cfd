def __init__(self, spec: Any, device: Any) -> None:
    with MPS_LOCK:
        self.build(spec, device)

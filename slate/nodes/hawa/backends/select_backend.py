def select_backend(requested: str = "auto") -> Backend:
    requested = requested.lower()
    if requested == "cuda":
        requested = "cuda:0"
    
    device = None
    if requested != "auto":
        try:
            device = torch.device(requested)
        except (RuntimeError, ValueError):
            raise ValueError("Use auto, cpu, mps, or cuda:<index>") from None
        
        if device.type not in ("cpu", "mps", "cuda") or (device.type != "cuda" and device.index is not None):
            raise ValueError("Use auto, cpu, mps, or cuda:<index>")
    
    candidates = [device] if device is not None else [torch.device("cuda:0"), torch.device("mps"), torch.device("cpu")]
    notes: List[str] = []
    
    for cand in candidates:
        try:
            if cand.type == "cuda" and not torch.cuda.is_available():
                raise RuntimeError("CUDA is unavailable; check GPU, driver and PyTorch build")
            if cand.type == "mps" and not torch.backends.mps.is_available():
                raise RuntimeError("MPS is unavailable; check architecture, macOS and PyTorch build")
            
            _probe(cand)
            backend = Backend(cand, requested, notes)
            backend.synchronize()
            return backend
        except (RuntimeError, NotImplementedError) as exc:
            if device is not None:
                raise RuntimeError(f"Cannot use {cand}: {exc}") from exc
            notes.append(f"{cand}: {exc}")
    
    raise RuntimeError("No usable backend: " + "; ".join(notes))

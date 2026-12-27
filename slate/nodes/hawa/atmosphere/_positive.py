def _positive(value: Any, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(name + ' must be a finite positive number')
    if isinstance(value, str):
        raise ValueError(name + ' must be a finite positive number')
    try:
        f = float(value)
    except (TypeError, ValueError):
        raise ValueError(name + ' must be a finite positive number')
    if not math.isfinite(f) or f <= 0:
        raise ValueError(name + ' must be a finite positive number')
    return f

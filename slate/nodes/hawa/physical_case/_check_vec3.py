def _check_vec3(val: Any, positive: bool, message: str) -> List[float]:
    if not isinstance(val, (list, tuple)) or len(val) != 3:
        raise ValueError(message)
    for x in val:
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or (positive and x <= 0):
            raise ValueError(message)
    return [float(x) for x in val]

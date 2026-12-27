def assess_long_window_stationarity(series: Any, window_fraction: Any = 0.5, max_drift: Any = 0.05) -> Dict[str, Any]:
    # Validate window_fraction and max_drift
    for param, name in [(window_fraction, "window_fraction"), (max_drift, "max_drift")]:
        if isinstance(param, bool) or not isinstance(param, (int, float)) or not math.isfinite(param):
            raise ValueError("Invalid stationarity parameters")
        if name == "window_fraction" and not (0.0 < param <= 1.0):
            raise ValueError("Invalid stationarity parameters")
        if name == "max_drift" and param <= 0:
            raise ValueError("Invalid stationarity parameters")
    
    # Validate series
    arr = np.asarray(series, dtype=np.float64)
    if arr.ndim != 1 or len(arr) < 8 or not np.isfinite(arr).all():
        raise ValueError("series must be a finite 1D array of length >= 8")
    
    # Compute tail window
    n = len(arr)
    window_size = max(4, int(round(n * float(window_fraction))))
    tail = arr[-window_size:]
    
    # Split tail into two halves
    mid = len(tail) // 2
    first = tail[:mid]
    second = tail[mid:]
    
    # Compute means and relative drift
    mean_first = float(np.mean(first))
    mean_second = float(np.mean(second))
    denom = max(abs(mean_second), 1e-12)
    relative_drift = abs(mean_second - mean_first) / denom
    
    return {
        'passed': bool(relative_drift <= float(max_drift)),
        'relative_drift': float(relative_drift),
        'mean_first': mean_first,
        'mean_second': mean_second,
        'window_samples': int(len(tail))
    }

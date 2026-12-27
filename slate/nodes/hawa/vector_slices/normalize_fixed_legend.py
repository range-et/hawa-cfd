def normalize_fixed_legend(values: Any, vmin: Any, vmax: Any) -> np.ndarray:
    # Validate vmin and vmax are finite int/float (not bool)
    for bound, name in [(vmin, "vmin"), (vmax, "vmax")]:
        if isinstance(bound, bool) or not isinstance(bound, (int, float)):
            raise ValueError("Fixed legend requires finite vmax > vmin")
        if not math.isfinite(bound):
            raise ValueError("Fixed legend requires finite vmax > vmin")
    
    # Validate vmax > vmin
    if not (vmax > vmin):
        raise ValueError("Fixed legend requires finite vmax > vmin")
    
    # Convert to float64 array
    arr = np.asarray(values, dtype=np.float64)
    
    # Compute normalized values
    norm = (arr - float(vmin)) / (float(vmax) - float(vmin))
    
    # Clip finite entries to [0.0, 1.0], preserve NaN
    result = np.where(np.isfinite(arr), np.clip(norm, 0.0, 1.0), np.nan)
    
    return result

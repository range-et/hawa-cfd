def grid_lines(start: Any, end: Any, stride: Any) -> np.ndarray:
    return np.r_[np.arange(start, end - 1e-9, stride), end]

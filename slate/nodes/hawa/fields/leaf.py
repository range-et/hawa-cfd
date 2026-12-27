def leaf(axes: List[np.ndarray], values: np.ndarray, valid: np.ndarray) -> Tuple[Any, Any, Any, Any, Any]:
    return axes, values, cell_corners(valid).all(axis=0), None, None

def uniform_cells(axes: Any) -> np.ndarray:
    widths = np.meshgrid(*[np.diff(a) for a in axes], indexing='ij')
    return np.isclose(widths[0], widths[1]) & np.isclose(widths[1], widths[2])

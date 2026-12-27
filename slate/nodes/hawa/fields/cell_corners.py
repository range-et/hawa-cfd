def cell_corners(arr: np.ndarray) -> np.ndarray:
    cells = tuple(n - 1 for n in arr.shape)
    return np.stack([
        arr[o[0]:o[0] + cells[0], o[1]:o[1] + cells[1], o[2]:o[2] + cells[2]]
        for o in CUBE
    ])

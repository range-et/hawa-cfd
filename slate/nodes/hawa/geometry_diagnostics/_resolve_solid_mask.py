def _resolve_solid_mask(solid_mask: Any, shape: List[int]) -> np.ndarray:
    target = tuple(shape)
    if solid_mask is None:
        return np.zeros(target, dtype=bool)
    if isinstance(solid_mask, np.ndarray):
        if solid_mask.shape != target or solid_mask.dtype != bool:
            raise ValueError('solid_mask array must match domain shape with bool dtype')
        return solid_mask
    total = math.prod(shape)
    if not isinstance(solid_mask, list) or any(type(i) is not int or i < 0 or i >= total for i in solid_mask):
        raise ValueError('solid_mask must be a 3D bool array or list of flat cell indices')
    grid = np.zeros(target, dtype=bool)
    if solid_mask:
        grid.flat[solid_mask] = True
    return grid

def validity_mask(fields: Dict[str, Any], name: str) -> np.ndarray:
    solid = display_solid(fields)
    if name not in ('vorticity', 'q'):
        return solid
    mask = solid.copy()
    for axis in range(solid.ndim):
        mask |= np.roll(solid, 1, axis) | np.roll(solid, -1, axis)
        first = [slice(None)] * solid.ndim
        first[axis] = 0
        mask[tuple(first)] = True
        last = [slice(None)] * solid.ndim
        last[axis] = -1
        mask[tuple(last)] = True
    return mask

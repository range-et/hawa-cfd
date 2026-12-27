def _validate_patch_bounds(parent_shape: Any, fine_shape: Any, lower: Any, upper: Any) -> None:
    msg = 'fine_case patch relative to parent case (lower=%s, upper=%s, parent shape=%s)' % (lower, upper, parent_shape)
    try:
        dimensions_match = len(lower) == len(parent_shape) and len(upper) == len(parent_shape)
    except TypeError:
        dimensions_match = False
    if not dimensions_match:
        raise ValueError(msg + ': Patch dimension mismatch')
    if any(type(x) is not int for x in (*lower, *upper)):
        raise ValueError(msg + ': Patch corners must be integer coarse indices')
    if any(lo < 2 or hi > n - 3 or hi - lo < 4 for lo, hi, n in zip(lower, upper, parent_shape)):
        raise ValueError(msg + ': Patch needs cubic-stencil clearance and at least four coarse intervals')
    expected = tuple(2 * (b - a) + 1 for a, b in zip(lower, upper))
    if tuple(fine_shape) != expected:
        raise ValueError(msg + ': Fine patch resolution must be 2*(upper-lower)+1; expected %s, got %s' % (expected, fine_shape))

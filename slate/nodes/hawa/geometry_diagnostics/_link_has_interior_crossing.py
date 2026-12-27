def _link_has_interior_crossing(min_t: float, max_t: float, sign_mask: int, tol: float = 1e-9) -> bool:
    if sign_mask == 0:
        return False
    return (max_t - min_t) > tol or sign_mask != 3

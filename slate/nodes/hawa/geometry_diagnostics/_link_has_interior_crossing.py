def _link_has_interior_crossing(hits: List[Tuple[float, int]], tol: float = 1e-9) -> bool:
    if not hits:
        return False
    ordered = sorted(hits, key=lambda item: item[0])
    cluster_t, pos, neg = ordered[0][0], ordered[0][1] > 0, ordered[0][1] < 0
    for t_val, sign in ordered[1:]:
        if t_val - cluster_t <= tol:
            pos = pos or sign > 0
            neg = neg or sign < 0
        else:
            if pos != neg:
                return True
            cluster_t, pos, neg = t_val, sign > 0, sign < 0
    return pos != neg

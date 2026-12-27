def trace_seed(p: np.ndarray, steps: Any, step: Any, tangent: Any, checkpoint: Any) -> Tuple[List[Any], str]:
    path = []
    for iteration in range(steps + 1):
        if iteration % 16 == 0:
            checkpoint(iteration)
        k1 = tangent(p)
        if isinstance(k1, str):
            if k1 == 'stalled':
                path.append(p.tolist())
                return path, 'stalled'
            else:  # left_flow
                return path, 'invalid_seed' if not path else 'left_flow'
        path.append(p.tolist())
        if iteration == steps:
            return path, 'completed'
        k2 = tangent(p + step * k1 / 2)
        if isinstance(k2, str):
            return path, k2
        k3 = tangent(p + step * k2 / 2)
        if isinstance(k3, str):
            return path, k3
        k4 = tangent(p + step * k3)
        if isinstance(k4, str):
            return path, k4
        p = p + step * (k1 + 2 * k2 + 2 * k3 + k4) / 6
    return path, 'completed'

def contours(points: Any, values: Any, valid: Any, shape: Any, levels: Any, checkpoint: Any = None) -> List[Any]:
    if checkpoint is None:
        checkpoint = lambda _n: None
    points = np.asarray(points)
    values = np.asarray(values)
    valid = np.asarray(valid)
    lines = []
    
    if (len(np.shape(shape)) != 1 or 
        any(type(n) is not int or not 2 <= n <= 100 for n in shape) or 
        len(points) != shape[0] * shape[1]):
        raise ValueError('Contours require a matching 2..100 by 2..100 plane grid')
    
    if len(levels) > 100:
        raise ValueError('At most 100 contour levels')
    
    nx, ny = shape
    
    for level in levels:
        if not np.isfinite(level):
            raise ValueError('Contour levels must be finite')
        for i in range(nx - 1):
            checkpoint(i)
            for j in range(ny - 1):
                a = i * ny + j
                for ids in ([a, a + ny, a + ny + 1], [a, a + ny + 1, a + 1]):
                    if not valid[ids].all():
                        continue
                    cut = [(points[x] + (level - values[x]) / (values[y] - values[x]) * (points[y] - points[x])).tolist() 
                           for x, y in itertools.combinations(ids, 2) 
                           if (values[x] <= level) != (values[y] <= level)]
                    if len(cut) == 2:
                        if len(lines) >= 100000:
                            raise ValueError('Contours exceed 100000 segment budget; reduce levels or resolution')
                        lines.append(cut)
    return lines

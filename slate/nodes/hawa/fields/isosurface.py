def isosurface(values: Any, level: Any, solid: Any = None, stride: Any = 1, max_faces: int = 100000, checkpoint: Any = None) -> Dict[str, Any]:
    if checkpoint is None:
        checkpoint = lambda _n: None
    values = np.asarray(values, float)
    if values.ndim != 3:
        raise ValueError('Isosurfaces require a 3D field')
    if not np.isfinite(level):
        raise ValueError('Level must be finite')
    stride = int(stride)
    if not (1 <= stride <= 16):
        raise ValueError('Stride must be 1..16')
    mask = solid if solid is not None else np.zeros(values.shape, bool)
    total = np.pad(mask.astype(np.int64).cumsum(0).cumsum(1).cumsum(2), ((1, 0),) * 3)
    def unit(ax, cell, extra):
        b = tuple(slice(ax[a][cell[a]], ax[a][cell[a] + 1] + 1) for a in range(3))
        fluid = np.r_[values[b][~mask[b]], extra or []]
        if not len(fluid) or not fluid.min() <= level < fluid.max():
            return None
        g = [np.arange(s.start, s.stop) for s in b]
        nd = values[np.ix_(*g)]
        return (g, nd) + _iso_classify(g, total) + (lambda c, e: _iso_half(g, nd, values, mask, level, c, e),)
    axes = [grid_lines(0, n - 1, stride).astype(int) for n in values.shape]
    full, mixed = _iso_classify(axes, total)
    cubic = uniform_cells(axes)
    nodes = values[np.ix_(*axes)]
    if stride > 1:
        refine = lambda c, e: unit(axes, c, e)
    else:
        refine = lambda c, e: _iso_half(axes, nodes, values, mask, level, c, e)
    return march(axes, nodes, level, full & cubic, mixed | ~cubic, refine, max_faces, checkpoint)

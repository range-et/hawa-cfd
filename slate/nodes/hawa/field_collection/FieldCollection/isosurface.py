def isosurface(self, level: Any, stride: Any) -> Dict[str, Any]:
    if not np.isfinite(level):
        raise ValueError('Level must be finite')
    if not (type(stride) is int and 1 <= stride <= 16):
        raise ValueError('Stride must be 1..16')
    from hawa.fields import CUBE, grid_lines, leaf, match_faces, march, uniform_cells
    corners = []
    for row in self.rows:
        local = np.array(list(itertools.product(*[(0, n - 1) for n in row['shape']])))
        world = row['origin'] + local @ row['basis'] * row['dx']
        corners.extend((world - self.origin) @ self.basis.T / self.dx)
    lo = np.min(corners, axis=0); hi = np.max(corners, axis=0)
    h = min(row['dx'] for row in self.rows) / self.dx; budget = [0]; walls = []
    for row in self.rows:
        t = ((row['origin'] + row['blocked'] @ row['basis'] * row['dx'] - self.origin) @ self.basis.T / self.dx - lo) / h
        walls.append((t[np.argsort(t[:, 0])] if len(t) else t, 0.5 * row['dx'] / self.dx / h * np.abs(row['basis'] @ self.basis.T).sum(axis=0)))
    def classify(ax):
        res = _iso_classify_grid(ax, lo, h, walls, self.sample, self.checkpoint, budget[0], 250000)
        budget[0] = res[4]; return res[:4]
    def refine(ax, val, vld, cell, step, extra):
        if step == 0.5:
            box = tuple(slice(i, i + 2) for i in cell)
            fluid = np.r_[val[box][vld[box]], extra or []]
            if not len(fluid) or not fluid.min() <= level < fluid.max(): return None
        sub_axes = [grid_lines(ax[k][cell[k]], ax[k][cell[k] + 1], step) for k in range(3)]
        sub, ok, full, mixed = classify(sub_axes)
        if step == 0.5:
            ids = tuple((CUBE + cell).T)
            return leaf(sub_axes, match_faces(sub_axes, sub, val[ids], vld[ids]), ok)
        return sub_axes, sub, full, mixed, lambda c, e: refine(sub_axes, sub, ok, c, 0.5, e)
    axes = [grid_lines(0, e, stride) for e in np.maximum((hi - lo) / h, 1)]
    values, valid, full, mixed = classify(axes)
    cubic = uniform_cells(axes)
    mesh = march(axes, values, level, full & cubic, mixed | ~cubic, lambda c, e: refine(axes, values, valid, c, 1 if stride > 1 else 0.5, e), 100000, self.checkpoint)
    mesh['vertices'] = (lo + np.asarray(mesh['vertices']).reshape(-1, 3) * h).tolist()
    return dict(mesh, display_sampling=dict(spacing_m=h * stride * self.dx, samples=budget[0]))

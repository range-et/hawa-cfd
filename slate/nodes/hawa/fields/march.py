def march(axes: Any, values: np.ndarray, level: Any, full: np.ndarray, mixed: Any, refine: Any, max_faces: int, checkpoint: Any = None, out: Any = None, drawn: Any = ()) -> Dict[str, Any]:
    if checkpoint is None:
        checkpoint = lambda _n: None
    vertices, faces = out if out is not None else ([], [])
    
    def _walk(ax, val, full_m, mix_m, ref, drn):
        corners = cell_corners(val)
        for count, cell in enumerate(np.argwhere(full_m & (corners.min(axis=0) <= level) & (corners.max(axis=0) > level))):
            if count % 128 == 0:
                checkpoint(count)
            ids = CUBE + cell
            pts = np.array([[ax[a][i[a]] for a in range(3)] for i in ids])
            nv, nf = _march_cell_tets(pts, val[tuple(ids.T)], float(level), len(vertices), len(faces), max_faces)
            vertices.extend(nv)
            faces.extend(nf)
        
        if mix_m is not None:
            around = np.pad(full_m, 1)
            for count, cell in enumerate(np.argwhere(mix_m & ~full_m)):
                if count % 16 == 0:
                    checkpoint(count)
                lo = [float(ax[a][cell[a]]) for a in range(3)]
                hi = [float(ax[a][cell[a] + 1]) for a in range(3)]
                touching = [box for box in drn if all(box[0][a] <= hi[a] + 1e-9 and box[1][a] >= lo[a] - 1e-9 for a in range(3))]
                for step in np.argwhere(around[tuple(slice(c, c + 3) for c in cell)]) - 1:
                    near = tuple(int(c) + int(d) for c, d in zip(cell, step))
                    if any(step):
                        touching.append(([float(ax[a][near[a]]) for a in range(3)], [float(ax[a][near[a] + 1]) for a in range(3)], val[tuple((CUBE + near).T)]))
                extra = (min(box[2].min() for box in touching), max(box[2].max() for box in touching)) if touching else None
                sub = ref(tuple(cell), extra)
                if sub is None:
                    continue
                subgrid, sampled = sub[:2]
                points = np.stack(np.meshgrid(*subgrid, indexing='ij'), -1)
                for box in touching:
                    on = np.all((points >= np.subtract(box[0], 1e-9)) & (points <= np.add(box[1], 1e-9)), axis=-1)
                    if on.any():
                        sampled[on] = tetra_value(np.array(box[0]), np.array(box[1]), box[2], points[on])
                _walk(subgrid, sampled, *sub[2:], touching)
    
    _walk(axes, values, full, mixed, refine, drawn)
    
    if out is None:
        vertices, faces = close_seams(vertices, faces, checkpoint)
        if len(faces) > max_faces:
            raise ValueError('Isosurface exceeds face budget. Increase stride or restrict the domain.')
    return {'vertices': vertices, 'faces': faces}

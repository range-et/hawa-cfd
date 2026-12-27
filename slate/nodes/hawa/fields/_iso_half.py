def _iso_half(axes: Any, nodes: np.ndarray, values: np.ndarray, mask: np.ndarray, level: Any, cell: Any, extra: Any) -> Any:
    b = tuple(slice(int(axes[a][cell[a]]), int(axes[a][cell[a] + 1]) + 1) for a in range(3))
    fluid = np.r_[values[b][~mask[b]], extra or []] if extra is not None else values[b][~mask[b]]
    if not len(fluid) or not fluid.min() <= level < fluid.max():
        return None
    subgrid = [grid_lines(s.start, s.stop - 1, 0.5) for s in b]
    corners, weights, valid = lattice_weights(mask, np.stack(np.meshgrid(*subgrid, indexing='ij'), -1).reshape(-1, 3))
    sampled = sum(weights[:, c] * values[tuple(corners[c].T)] for c in range(len(corners)))
    shape = tuple(len(g) for g in subgrid)
    ids = tuple((CUBE + cell).T)
    sampled = match_faces(subgrid, sampled.reshape(shape), nodes[ids], ~mask[tuple(np.asarray(axes[a])[ids[a]] for a in range(3))])
    return leaf(subgrid, sampled, valid.reshape(shape))

def _bin_segments(
    starts: np.ndarray,
    segments: np.ndarray,
) -> Tuple[Dict[Tuple[int, int, int], List[int]], np.ndarray, float, float, np.ndarray, np.ndarray]:
    ends = starts + segments
    seg_min = np.minimum(starts, ends)
    seg_max = np.maximum(starts, ends)
    seg_len = np.linalg.norm(segments, axis=1)
    cell_size = float(seg_len.max())
    inv_cell = 1.0 / cell_size
    pad = cell_size * 1e-5
    grid_origin = seg_min.min(axis=0)
    lo_all = np.floor((seg_min - grid_origin) * inv_cell).astype(int)
    hi_all = np.floor((seg_max - grid_origin) * inv_cell).astype(int)
    max_cell = hi_all.max(axis=0)
    bins: Dict[Tuple[int, int, int], List[int]] = defaultdict(list)
    for i in range(len(starts)):
        lx, ly, lz = int(lo_all[i, 0]), int(lo_all[i, 1]), int(lo_all[i, 2])
        hx, hy, hz = int(hi_all[i, 0]), int(hi_all[i, 1]), int(hi_all[i, 2])
        for ix in range(lx, hx + 1):
            for iy in range(ly, hy + 1):
                for iz in range(lz, hz + 1):
                    bins[(ix, iy, iz)].append(i)
    return bins, grid_origin, inv_cell, pad, max_cell, seg_len

def refinement_mass_conservation(coarse_rho: Any, fine_rho: Any, lower: Any, upper: Any, ratio: Any = 2) -> Dict[str, float]:
    if not isinstance(ratio, int) or ratio != 2:
        raise ValueError('Only 2:1 refinement ratio is supported')
    
    cr = np.asarray(coarse_rho, dtype=np.float64)
    fr = np.asarray(fine_rho, dtype=np.float64)
    
    if not (cr.ndim == 3 and fr.ndim == 3 and np.isfinite(cr).all() and np.isfinite(fr).all() and (cr > 0).all() and (fr > 0).all()):
        raise ValueError('coarse_rho and fine_rho must be finite positive 3D arrays')
    
    if not (isinstance(lower, (list, tuple)) and isinstance(upper, (list, tuple))):
        raise ValueError('Fine patch shape does not match coarse bounds and ratio')
    
    if any(isinstance(x, bool) for x in lower) or any(isinstance(x, bool) for x in upper):
        raise ValueError('Fine patch shape does not match coarse bounds and ratio')
    
    if len(lower) != 3 or len(upper) != 3:
        raise ValueError('Fine patch shape does not match coarse bounds and ratio')
    
    for a in range(3):
        if not (0 <= lower[a] < upper[a] <= cr.shape[a]):
            raise ValueError('Fine patch shape does not match coarse bounds and ratio')
    
    cell_fine_shape = tuple((upper[a] - lower[a]) * ratio for a in range(3))
    vertex_fine_shape = tuple((upper[a] - lower[a]) * ratio + 1 for a in range(3))
    if fr.shape == cell_fine_shape:
        coarse_mass = float(cr[lower[0]:upper[0], lower[1]:upper[1], lower[2]:upper[2]].sum())
        fine_mass = float(fr.sum() / (ratio ** 3))
    elif fr.shape == vertex_fine_shape and all(upper[a] < cr.shape[a] for a in range(3)):
        cw = [np.ones(upper[a] - lower[a] + 1, dtype=np.float64) for a in range(3)]
        fw = [np.ones(fr.shape[a], dtype=np.float64) for a in range(3)]
        for a in range(3):
            cw[a][0] = cw[a][-1] = 0.5
            fw[a][0] = fw[a][-1] = 0.5
        c_slice = cr[lower[0]:upper[0] + 1, lower[1]:upper[1] + 1, lower[2]:upper[2] + 1]
        coarse_mass = float((c_slice * cw[0][:, None, None] * cw[1][None, :, None] * cw[2][None, None, :]).sum())
        fine_mass = float((fr * fw[0][:, None, None] * fw[1][None, :, None] * fw[2][None, None, :]).sum() / (ratio ** 3))
    else:
        raise ValueError('Fine patch shape does not match coarse bounds and ratio')
    
    rel_error = abs(fine_mass - coarse_mass) / max(abs(coarse_mass), 1e-12)
    
    return {'coarse_mass': coarse_mass, 'fine_mass': fine_mass, 'relative_error': float(rel_error)}

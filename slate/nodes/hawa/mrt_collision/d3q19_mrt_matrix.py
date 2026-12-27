def d3q19_mrt_matrix(e: Any) -> Tuple[np.ndarray, np.ndarray]:
    e_arr = np.asarray(e, dtype=np.float64)
    if e_arr.shape != (19, 3) or not np.isfinite(e_arr).all():
        raise ValueError('Expected (19, 3) D3Q19 velocity set')
    
    cx = e_arr[:, 0]
    cy = e_arr[:, 1]
    cz = e_arr[:, 2]
    c2 = cx**2 + cy**2 + cz**2
    
    M = np.empty((19, 19), dtype=np.float64)
    M[0] = np.ones(19)
    M[1] = 19 * c2 - 30
    M[2] = (21 * c2**2 - 53 * c2 + 24) / 2
    M[3] = cx
    M[4] = (5 * c2 - 9) * cx
    M[5] = cy
    M[6] = (5 * c2 - 9) * cy
    M[7] = cz
    M[8] = (5 * c2 - 9) * cz
    M[9] = 3 * cx**2 - c2
    M[10] = (3 * c2 - 5) * (3 * cx**2 - c2)
    M[11] = cy**2 - cz**2
    M[12] = (3 * c2 - 5) * (cy**2 - cz**2)
    M[13] = cx * cy
    M[14] = cy * cz
    M[15] = cz * cx
    M[16] = (cy**2 - cz**2) * cx
    M[17] = (cz**2 - cx**2) * cy
    M[18] = (cx**2 - cy**2) * cz
    
    diag = np.sum(M * M, axis=1)
    if np.any(diag <= 0):
        raise ValueError('Orthogonality diagonal elements must be positive')
    
    M_inv = M.T / diag[None, :]
    return M, M_inv

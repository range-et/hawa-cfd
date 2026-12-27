def world_basis(origin_world_m: Any, basis: Any) -> Tuple[np.ndarray, np.ndarray]:
    origin = finite_vectors([origin_world_m], 1)[0]
    basis_arr = finite_vectors(basis, 3)
    if not (np.allclose(basis_arr @ basis_arr.T, np.eye(3), rtol=0.0, atol=1e-10) and
            np.isclose(np.linalg.det(basis_arr), 1.0, rtol=0.0, atol=1e-10)):
        raise ValueError('World basis must be orthonormal and right handed')
    return origin, basis_arr

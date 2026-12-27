def geometry(spec: Dict[str, Any]) -> Tuple[np.ndarray, np.ndarray, float]:
    dx = float(spec['dx'])
    spacing = float(spec.get('spacing', dx))
    
    if not np.isfinite([spacing, dx]).all() or min(spacing, dx) <= 0:
        raise ValueError('Boundary mapping requires a finite right-handed orthonormal basis and positive spacing')
    
    basis = np.asarray(spec.get('basis', np.eye(3)), float)
    if basis.shape != (3, 3) or not np.isfinite(basis).all():
        raise ValueError('Boundary mapping requires a finite right-handed orthonormal basis and positive spacing')
    
    if not np.allclose(basis @ basis.T, np.eye(3), atol=1e-7) or np.linalg.det(basis) < 0.999999:
        raise ValueError('Boundary mapping requires a finite right-handed orthonormal basis and positive spacing')
    
    origin = np.asarray(spec.get('origin', [0.0, 0.0, 0.0]), float) * dx / spacing
    if origin.shape != (3,) or not np.isfinite(origin).all():
        raise ValueError('Boundary mapping requires a finite right-handed orthonormal basis and positive spacing')
    
    return origin, basis, dx

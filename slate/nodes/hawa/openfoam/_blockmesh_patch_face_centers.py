def _blockmesh_patch_face_centers(origin: Any, size: Any, cells: Any, face: str) -> List[Tuple[float, float, float]]:
    nx, ny, nz = cells
    x0, y0, z0 = origin
    lx, ly, lz = size
    
    xs = x0 + (np.arange(nx) + 0.5) * (lx / nx)
    ys = y0 + (np.arange(ny) + 0.5) * (ly / ny)
    zs = z0 + (np.arange(nz) + 0.5) * (lz / nz)
    
    centers = []
    
    if face in ('x-', 'x+'):
        x_val = x0 if face == 'x-' else x0 + lx
        for k in range(nz):
            for j in range(ny):
                centers.append((float(x_val), float(ys[j]), float(zs[k])))
    elif face in ('y-', 'y+'):
        y_val = y0 if face == 'y-' else y0 + ly
        for k in range(nz):
            for i in range(nx):
                centers.append((float(xs[i]), float(y_val), float(zs[k])))
    else:  # 'z-', 'z+'
        z_val = z0 if face == 'z-' else z0 + lz
        for j in range(ny):
            for i in range(nx):
                centers.append((float(xs[i]), float(ys[j]), float(z_val)))
    
    return centers

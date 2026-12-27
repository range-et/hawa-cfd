def scalar(fields: Dict[str, Any], name: str, spec: Dict[str, Any]) -> np.ndarray:
    u = fields['velocity']
    speed = np.linalg.norm(u, axis=0)
    
    if name == 'speed':
        return speed
    elif name in ('pressure', 'density'):
        return fields[name]
    elif name in ('ux', 'uy', 'uz'):
        axis = ('ux', 'uy', 'uz').index(name)
        return u[axis] if axis < len(u) else np.zeros_like(speed)
    elif name == 'cp':
        p = fields['pressure']
        rho = spec.get('density', 1.225)
        U = spec.get('speed', 1)
        p_ref = spec.get('reference_pressure', 0)
        return (p - p_ref) / (0.5 * rho * U ** 2)
    elif name in ('vorticity', 'q'):
        d = len(u)
        g = np.zeros((3, 3) + speed.shape)
        dx = spec.get('physical_dx', spec.get('dx', 1))
        for i in range(d):
            for j in range(d):
                g[i, j] = np.gradient(u[i], dx, axis=j, edge_order=2)
        
        if name == 'vorticity':
            return np.sqrt((g[2,1]-g[1,2])**2 + (g[0,2]-g[2,0])**2 + (g[1,0]-g[0,1])**2)
        else:  # q
            sym = (g + g.swapaxes(0, 1)) / 2
            rot = (g - g.swapaxes(0, 1)) / 2
            return 0.5 * np.sum(rot * rot - sym * sym, axis=(0, 1))
    else:
        raise ValueError('Field: speed, pressure, density, ux, uy, uz, cp, vorticity or q')

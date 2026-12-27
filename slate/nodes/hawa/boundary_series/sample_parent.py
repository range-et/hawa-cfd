def sample_parent(arrays: Dict[str, Any], parent: Dict[str, Any], world: Any, child_solid: Any, checkpoint: Any = None, return_strain: bool = False) -> Tuple[Any, ...]:
    if checkpoint is None:
        checkpoint = lambda _n: None
    origin, basis, dx = geometry(parent)
    points = (np.asarray(world) - origin) @ basis.T / dx
    n = np.asarray(arrays['pressure'].shape)
    active = ~np.asarray(child_solid, bool)
    points[np.abs(points) < 1e-9] = 0.0
    ground, factors, points, height, z0 = _ground_factors(points, parent, active, n, float(dx))
    points[np.abs(points - (n - 1)) < 1e-9] = np.broadcast_to(n - 1, points.shape)[np.abs(points - (n - 1)) < 1e-9]
    if np.any(active & (np.any(points < 0, axis=1) | np.any(points > n - 1, axis=1))):
        raise ValueError('Child fluid has missing parent coverage; enlarge the parent domain')
    points = np.clip(points, 0, n - 1)
    lo = np.floor(points).astype(int)
    hi = np.minimum(lo + 1, n - 1)
    w = points - lo
    velocity = np.zeros((len(points), 3))
    pressure = np.zeros(len(points))
    support = np.zeros(len(points))
    solid = arrays.get('solid', np.zeros(tuple(n), bool))
    if return_strain:
        strain_source = arrays.get('strain_rate')
        if strain_source is None:
            grad = np.array([np.gradient(v, dx, edge_order=2) for v in arrays['velocity']])
            strain_source = 0.5 * (grad + grad.swapaxes(0, 1))
        strain = np.zeros((len(points), 3, 3))
    for corner in itertools.product((0, 1), repeat=3):
        checkpoint(0)
        ix = np.where(corner, hi, lo)
        weight = np.prod(np.where(corner, w, 1 - w), axis=1) * ~solid[tuple(ix.T)]
        support += weight
        velocity += weight[:, None] * arrays['velocity'][:, ix[:, 0], ix[:, 1], ix[:, 2]].T
        pressure += weight * arrays['pressure'][tuple(ix.T)]
        if return_strain:
            strain += weight[:, None, None] * strain_source[:, :, ix[:, 0], ix[:, 1], ix[:, 2]].transpose(2, 0, 1)
    if np.any(active & (support < 1e-8)):
        raise ValueError('Child fluid has no parent fluid support; move the boundary or resolve the parent geometry')
    velocity /= np.maximum(support[:, None], 1e-30)
    pressure /= np.maximum(support, 1e-30)
    if return_strain:
        strain /= np.maximum(support[:, None, None], 1e-30)
        if ground.any():
            for axis in (0, 1):
                strain[ground, axis, 2] = strain[ground, 2, axis] = 0.5 * velocity[ground, axis] / (np.log1p(0.5 * dx / z0) * (height + z0))
            strain[ground, 2, 2] = velocity[ground, 2] / (0.5 * dx)
        strain[~active] = 0.0
    velocity *= factors
    velocity[~active] = 0.0
    pressure[~active] = 0.0
    report = dict(ground_extended=int(ground.sum()), partial_fluid_stencil=int((active & (support < 1.0 - 1e-7)).sum()), minimum_fluid_support=float(support[active].min()) if active.any() else 0.0)
    result = (velocity @ basis, pressure, report)
    if return_strain:
        return result + (np.einsum('ai,nab,bj->nij', basis, strain, basis),)
    return result

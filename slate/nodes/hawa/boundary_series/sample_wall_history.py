def sample_wall_history(arrays: Dict[str, Any], parent: Dict[str, Any], child: Dict[str, Any], checkpoint: Any = None) -> Any:
    if checkpoint is None:
        checkpoint = lambda _n: None
    if 'wall_velocity' not in arrays:
        return None
    pc = parent.get('neutral_precursor', {})
    cc = child.get('neutral_precursor', {})
    po, pb, pdx = geometry(parent)
    co, cb, cdx = geometry(child)
    ph = (pc.get('wall_sample_index', 0) + 0.5) * pdx
    ch = (cc.get('wall_sample_index', 0) + 0.5) * cdx
    if not np.allclose(pb[2], cb[2], rtol=0, atol=1e-10):
        return None
    if abs(((co - 0.5 * cdx * cb[2]) - (po - 0.5 * pdx * pb[2])) @ pb[2]) > 1e-9:
        return None
    if not np.isclose(ph, ch, rtol=0, atol=1e-10):
        return None
    if pc.get('wall_filter_seconds', 0.0) != cc.get('wall_filter_seconds', 0.0):
        return None
    nx, ny = child['shape'][:2]
    xy = np.indices((nx, ny)).reshape(2, -1).T
    world = co + np.column_stack((xy, np.zeros(len(xy)))) @ cb * cdx
    ground_solid = arrays.get('solid', np.zeros(parent['shape'], bool))[:, :, 0]
    proxy = dict(
        pressure=np.zeros((*parent['shape'][:2], 3)),
        velocity=np.broadcast_to(arrays['wall_velocity'][..., None], (3, *parent['shape'][:2], 3)),
        solid=np.broadcast_to(ground_solid[..., None], (*parent['shape'][:2], 3))
    )
    world -= ((world - po) @ pb[2])[:, None] * pb[2]
    child_ground = solid_mask(child)[:, :, 0].ravel()
    velocity, _, _ = sample_parent(proxy, parent, world, child_ground, checkpoint)
    return (velocity @ cb.T).T.reshape(3, nx, ny)

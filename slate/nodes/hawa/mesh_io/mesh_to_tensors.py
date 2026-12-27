def mesh_to_tensors(
    source: Any,
    domain: Any,
    curved_walls: bool = False,
    checkpoint: Any = None,
) -> Dict[str, Any]:
    geometry = load_mesh(source) if isinstance(source, (str, Path)) else source
    shape, dx, origin = _domain(domain)
    solid = voxelize_mesh(geometry, domain, checkpoint=checkpoint)
    mask = np.zeros(tuple(shape), dtype=bool)
    mask.ravel()[solid] = True
    wall_links = (
        wall_links_for_mesh(geometry, domain, solid=solid, checkpoint=checkpoint)
        if curved_walls
        else None
    )
    return {
        'shape': list(shape),
        'dx': float(dx),
        'origin_world_m': origin.tolist(),
        'solid': solid,
        'solid_mask': mask,
        'wall_links': wall_links,
    }

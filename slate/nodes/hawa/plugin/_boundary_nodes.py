def _boundary_nodes(solver: Any, flow: Any) -> Any:
    import torch
    shape = [int(n) for n in flow.resolution]
    mask = None
    for boundary in getattr(solver, 'post_boundaries', None) or []:
        if isinstance(boundary, (lt.BounceBackBoundary, SlipBoundary)):
            part = boundary.make_no_collision_mask(shape, flow.context).detach().cpu().numpy().astype(bool)
            mask = part if mask is None else mask | part
    if mask is None:
        return None
    if hasattr(flow, 'solid'):
        mask &= ~flow.solid.detach().cpu().numpy()
    return mask if mask.any() else None

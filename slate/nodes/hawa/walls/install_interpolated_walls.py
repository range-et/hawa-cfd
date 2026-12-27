def install_interpolated_walls(simulation: Any, links: Any) -> Any:
    from collections import deque
    import numpy as np
    import torch

    direction, index, distance, e, behind, fallback_mask = _validate_wall_links(simulation.flow, links)
    flow = simulation.flow
    ctx = flow.context
    shape = tuple(flow.resolution)
    simulation.wall_fallback_links = int(fallback_mask.sum())
    
    qi = torch.tensor(direction, device=ctx.device, dtype=torch.long)
    oi = torch.tensor(np.asarray(flow.stencil.opposite)[direction], device=ctx.device, dtype=torch.long)
    ix = torch.tensor(index, device=ctx.device, dtype=torch.long)
    bi = torch.tensor(np.ravel_multi_index(behind.T, shape), device=ctx.device, dtype=torch.long)
    q = ctx.convert_to_tensor(distance)
    ev = ctx.convert_to_tensor(e)
    fallback = torch.tensor(fallback_mask, device=ctx.device, dtype=torch.bool)
    
    simulation.wall_history = deque(maxlen=20)
    pending = {}
    
    def _capture():
        f = flow.f.view(flow.stencil.q, -1)
        incoming = f[qi, ix].clone()
        opposite = f[oi, ix].clone()
        back = f[qi, bi].clone()
        interpolated = torch.where(
            q < 0.5,
            2.0 * q * incoming + (1.0 - 2.0 * q) * back,
            incoming / (2.0 * q) + (1.0 - 1.0 / (2.0 * q)) * opposite
        )
        reflected = torch.where(fallback, incoming, interpolated)
        pending['reflected'] = reflected
        pending['incoming'] = incoming
    
    def _reconstruct():
        f = flow.f.view(flow.stencil.q, -1)
        reflected = pending.pop('reflected')
        incoming = pending.pop('incoming')
        f[oi, ix] = reflected
        simulation.wall_history.append(
            torch.sum((incoming + reflected)[:, None] * ev, dim=0).detach().clone()
        )
    
    coordinator(simulation).register('interpolated-walls', _capture, _reconstruct)
    return simulation

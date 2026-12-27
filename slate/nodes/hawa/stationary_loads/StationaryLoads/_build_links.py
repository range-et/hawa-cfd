def _build_links(self, flow: Any, owner: np.ndarray, parsed: List[Any], origin: np.ndarray, transform: np.ndarray) -> List[Any]:
    out = []
    for number, body in enumerate(parsed, 1):
        links = []
        for i, e in enumerate(flow.stencil.e):
            if not any(e):
                continue
            e = np.asarray(e, dtype=int)
            fluid = np.roll(owner == 0, tuple(int(v) for v in e), (0, 1, 2))
            link_mask = (owner == number) & fluid
            coords = np.argwhere(link_mask)
            world_position = origin + (coords - 0.5 * e) * self.dx @ transform
            arm = torch.tensor(world_position - np.asarray(body.moment_origin_world_m), dtype=torch.float64, device='cpu')
            vector = torch.tensor(e @ transform, dtype=torch.float64, device='cpu')
            links.append((i, torch.tensor(link_mask, device='cpu'), arm, vector))
        out.append((body.body_id, links))
    return out

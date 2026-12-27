def __init__(self, flow: Any, mask: torch.Tensor, window: int) -> None:
    super().__init__(mask)
    self.links: List[Tuple[int, Any, torch.Tensor]] = []
    self.history: deque = deque(maxlen=window)
    for i, e in enumerate(flow.stencil.e):
        if not any(e):
            continue
        fluid_source = ~torch.roll(mask, tuple(int(v) for v in e), (0, 1, 2))
        self.links.append((i, e, mask & fluid_source))

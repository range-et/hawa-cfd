def __init__(self, flow: Any) -> None:
    self.mask = flow.context.zero_tensor(flow.resolution, dtype=torch.bool)
    self.mask[-1] = True

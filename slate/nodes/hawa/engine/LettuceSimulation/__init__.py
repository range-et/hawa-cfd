def __init__(self, case: str = "tgv2d-bgk", device: str = "auto", size: Optional[int] = None) -> None:
    self.backend = select_backend(device)
    self.context = lt.Context(device=self.backend.device, dtype=torch.float32, use_native=False)
    self.flow, self.simulation = make_case(case, self.context, size)
    self.case = case
    self.elapsed_seconds = 0.0

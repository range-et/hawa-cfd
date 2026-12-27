def __call__(self, steps: int, checkpoint: Any = None) -> None:
    if checkpoint is None:
        checkpoint = lambda _n: None
    with torch.no_grad():
        for _ in range(steps):
            checkpoint(self.coarse.flow.i)
            old = self.coarse.flow.f.clone()
            self.coarse(1)
            new = self.coarse.flow.f
            self.fine(1)
            self.inject((old + new) * 0.5)
            self.fine(1)
            self.inject(new)
            self.restrict()

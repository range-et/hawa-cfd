def checkpoint(self, steps: Any, state: str = 'running') -> None:
    held = self.drop_device()
    with self.condition:
        self.steps = steps
        while self.paused and not self.cancelled:
            self.state = 'paused'
            self.condition.wait()
        if self.cancelled:
            raise Cancelled('Evaluation cancelled')
        self.state = state
    if held:
        self.take_device(state)

def checkpoint(self) -> bool:
    with self.condition:
        while self.paused and not self.cancelled:
            self.state = 'paused'
            self.condition.wait()
        if self.cancelled:
            return False
        self.state = 'running'
        return True

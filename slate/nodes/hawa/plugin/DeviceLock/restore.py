def restore(self, depth: int) -> None:
    if depth:
        self.acquire()
        with self.condition:
            self.depth = depth

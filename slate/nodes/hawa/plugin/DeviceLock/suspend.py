def suspend(self) -> int:
    with self.condition:
        if self.owner != threading.get_ident():
            return 0
        depth, self.depth, self.owner = self.depth, 0, None
        self.condition.notify_all()
        return depth

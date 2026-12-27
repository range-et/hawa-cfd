def release(self) -> None:
    with self.condition:
        if self.owner != threading.get_ident():
            raise RuntimeError('Device lock released by a thread that does not hold it')
        self.depth -= 1
        if not self.depth:
            self.owner = None
            self.condition.notify_all()

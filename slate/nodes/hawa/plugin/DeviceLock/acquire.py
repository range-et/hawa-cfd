def acquire(self, timeout: Any = None, stop: Any = None) -> bool:
    me = threading.get_ident()
    with self.condition:
        if self.owner == me:
            self.depth += 1
            return True
        ticket = object()
        self.queue.append(ticket)
        ready = lambda: self.owner is None and self.queue[0] is ticket
        acquired = False
        try:
            if stop is None:
                acquired = self.condition.wait_for(ready, timeout)
            else:
                while not ready() and not stop():
                    self.condition.wait(0.05)
                acquired = ready()
        finally:
            if not acquired:
                self.queue.remove(ticket)
                self.condition.notify_all()
        if not acquired:
            return False
        self.queue.pop(0)
        self.owner, self.depth = me, 1
        return True

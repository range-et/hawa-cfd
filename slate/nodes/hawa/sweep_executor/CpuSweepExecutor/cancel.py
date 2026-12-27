def cancel(self, handle: str) -> None:
    run = self._run(handle)
    with run.condition:
        run.cancelled = True
        run.condition.notify_all()

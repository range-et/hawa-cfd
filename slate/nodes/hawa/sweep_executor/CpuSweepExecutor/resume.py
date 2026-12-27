def resume(self, handle: str) -> None:
    run = self._run(handle)
    with run.condition:
        run.paused = False
        run.condition.notify_all()

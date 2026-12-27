def pause(self, handle: str) -> None:
    run = self._run(handle)
    with run.condition:
        run.paused = True

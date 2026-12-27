def _release_frames(self) -> None:
    from hawa.fields import FRAMES, LOCK
    with LOCK:
        for key in self.frames:
            FRAMES.pop(key, None)
    self.frames.clear()
    self.details.clear()

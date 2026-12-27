def control(self, action: Any) -> None:
    with self.condition:
        super().control(action)
        if action == 'close':
            self._release_frames()

def register(self, name: str, after_collision: Optional[Callable[[], Any]] = None, after_stream: Optional[Callable[[], Any]] = None) -> None:
    if name in self.names:
        raise ValueError('Duplicate step extension: ' + name)
    self.names.add(name)
    if after_collision is not None:
        self.after_collision.append(after_collision)
    if after_stream is not None:
        self.after_stream.append(after_stream)

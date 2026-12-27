def __init__(self, request: Any) -> None:
    super().__init__(request)
    self.target = len(request['operating_points'])
    self.details = {}
    self.frames = set()
    self.progress = None
    self.cleanup = None

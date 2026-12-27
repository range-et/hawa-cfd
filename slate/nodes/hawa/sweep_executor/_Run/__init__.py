def __init__(self, entry: Dict[str, Any], generation: int) -> None:
    self.entry = entry
    self.generation = generation
    self.condition = threading.Condition()
    self.paused = False
    self.cancelled = False
    self.state = 'queued'
    self.reason = ''
    self.result = None
    self.session = None
    self._cap = None
    self.thread = None
    self.details = None

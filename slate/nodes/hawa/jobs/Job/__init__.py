def __init__(self, request: Any) -> None:
    self.request = copy.deepcopy(request)
    self.id = str(uuid.uuid4())
    self.condition = threading.Condition()
    self.cancelled = False
    self.paused = False
    self.disposed = False
    self.cleanup_pending = False
    self.session = None
    self.result = None
    self.error = None
    self.state = 'queued'
    self.steps = 0
    self.target = request.get('steps', 200)
    self.key = case_key(request)
    self.holds_device = False
    self.thread = threading.Thread(target=self.work, name='Hawa evaluation ' + self.id[:8], daemon=True)

def __init__(self) -> None:
    self.condition = threading.Condition(threading.Lock())
    self.owner = None
    self.depth = 0
    self.queue = []

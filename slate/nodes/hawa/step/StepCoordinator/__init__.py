def __init__(self, simulation: Any) -> None:
    self.simulation = simulation
    self.after_collision = []
    self.after_stream = []
    self.names = set()

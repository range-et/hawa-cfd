def __init__(self, session: Any, entry: Dict[str, Any]) -> None:
    super().__init__(
        session.flow,
        entry['spec'],
        entry['body_indices'],
        entry['request']['bodies'],
        entry['origin_world_m'],
        entry['basis'],
        capacity=entry['steps']
    )
    self.session = session
    self.entry = entry
    self.load_samples = []
    self.probe_samples = []
    self.last_field = None
    self.last_quality = None

class MovingBoundaries:
    sim: Any
    flow: Any
    spec: Dict[str, Any]
    bodies: List[Dict[str, Any]]
    dx: float
    dt: float
    tensor: Any
    points: torch.Tensor
    border: torch.Tensor
    static: torch.Tensor
    base_mask: torch.Tensor
    boundary_index: int
    sdfs: Dict[str, torch.Tensor]
    history: deque
    transition_mass: float
    poses: List[Dict[str, Any]]

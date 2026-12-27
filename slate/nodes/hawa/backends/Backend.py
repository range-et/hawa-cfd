@dataclass
class Backend:
    device: torch.device
    requested: str
    notes: List[str] = field(default_factory=list)

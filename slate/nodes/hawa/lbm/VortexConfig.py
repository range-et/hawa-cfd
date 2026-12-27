@dataclass(frozen=True)
class VortexConfig:
    size: int = 64
    tau: float = 0.8
    speed: float = 0.04

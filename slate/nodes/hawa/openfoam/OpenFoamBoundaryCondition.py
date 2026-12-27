class OpenFoamBoundaryCondition(OpenFoamPayload):
    type: Literal["velocity", "pressure", "wall", "slip", "periodic"]
    velocity: Optional[Vector] = None
    pressure_pa: Optional[StrictFloat] = None
    profile: Literal["uniform", "parabolic"] = "uniform"
    profile_axis: Optional[Literal[0, 1, 2]] = None

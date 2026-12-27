class MotionEvaluation(Payload):
    """Motion Evaluate job request; the job envelope keys are declared too."""
    kind: Literal['motion_evaluate'] = 'motion_evaluate'
    case: Dict[str, Any] = Field(default_factory=dict, description='Case spec, validated by the session')
    device: StrictStr = 'auto'
    period: Positive = Field(1.0, description='Common motion period, s')
    settle_cycles: Annotated[StrictInt, Field(ge=0, le=20)] = 1
    cycles: Annotated[StrictInt, Field(ge=1, le=20)] = 1
    metric: Literal['force', 'torque', 'power', 'input_power'] = 'input_power'
    axis: Annotated[StrictInt, Field(ge=0, le=2)] = Field(0, description='Domain axis for force and torque')
    body_id: Optional[Annotated[StrictStr, Field(min_length=1)]] = Field(None, description='Default: the first moving body')

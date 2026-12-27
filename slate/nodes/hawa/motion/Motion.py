class Motion(Payload):
    """Prescribed rigid motion. Unused parameters for the chosen type are ignored."""
    kind: Literal['Motion'] = Field('Motion', description='Grasshopper object tag')
    type: Literal['fixed', 'translation', 'rotation', 'oscillation'] = 'fixed'
    axis: Vector = Field([1.0, 0.0, 0.0], description='Nonzero direction or rotation axis, domain-local')
    ramp: NonNegative = Field(0.0, description='Startup ramp, s')
    speed: StrictFloat = Field(0.0, description='Translation speed, m/s')
    rpm: StrictFloat = Field(0.0, description='Rotation rate, revolutions per minute')
    amplitude: StrictFloat = Field(0.0, description='Oscillation amplitude, m (translation) or rad (rotation)')
    frequency: NonNegative = Field(0.0, description='Oscillation frequency, Hz')
    phase: StrictFloat = Field(0.0, description='Oscillation phase, rad')
    mode: Literal['translation', 'rotation'] = Field('translation', description='Oscillation mode')

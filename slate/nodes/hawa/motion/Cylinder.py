class Cylinder(Payload):
    """Cylinder along the body's local z axis."""
    type: Literal['cylinder']
    center: Vector = Field(description='Centre, m')
    radius: Positive = Field(description='Radius, m')
    length: Positive = Field(description='Length, m')

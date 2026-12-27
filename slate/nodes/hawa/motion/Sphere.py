class Sphere(Payload):
    type: Literal['sphere']
    center: Vector = Field(description='Centre, m')
    radius: Positive = Field(description='Radius, m')

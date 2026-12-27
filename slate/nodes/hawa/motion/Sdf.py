class Sdf(Payload):
    """Signed distances (negative inside) on a regular grid, C order (z fastest)."""
    type: Literal['sdf']
    origin: Vector = Field(description='First sample position, m')
    shape: Annotated[List[Annotated[StrictInt, Field(ge=3)]], Field(min_length=3, max_length=3)]
    spacing: Positive = Field(description='Sample spacing, m')
    values: Annotated[List[StrictFloat], Field(max_length=200000, fail_fast=True)] = Field(description='Signed distances, m')

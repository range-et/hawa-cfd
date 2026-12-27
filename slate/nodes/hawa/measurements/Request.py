class Request(MeasurementPayload):
    schema_: Literal['hawa-measurement-1'] = Field(alias='schema')
    identity: Identity
    references: References
    bodies: Annotated[List[Body], Field(min_length=1, max_length=4)]
    window: Window
    load_axis_world: Optional[Vector] = None

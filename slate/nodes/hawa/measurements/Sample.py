class Sample(MeasurementPayload):
    schema_: Literal['hawa-measurement-1'] = Field(alias='schema')
    identity: Identity
    body_id: Identifier
    step: Count
    time_s: NonNegative
    force_world_n: Optional[Vector]
    torque_world_nm: Optional[Vector]
    valid: StrictBool
    reason: StrictStr
    quality: Literal['accepted', 'warning', 'rejected']

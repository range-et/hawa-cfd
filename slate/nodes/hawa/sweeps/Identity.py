class Identity(Payload):
    candidate_id: StrictStr = Field(min_length=1)
    generation: StrictInt = Field(ge=0)
    geometry_hash: StrictStr = Field(min_length=1)
    case_hash: StrictStr = Field(min_length=1)
    case_id: Optional[StrictStr] = Field(default=None, min_length=1)
    revision: Optional[StrictInt] = Field(default=None, ge=0)

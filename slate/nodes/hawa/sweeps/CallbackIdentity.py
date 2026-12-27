class CallbackIdentity(Payload):
    candidate_id: StrictStr = Field(min_length=1)
    generation: StrictInt = Field(ge=0)

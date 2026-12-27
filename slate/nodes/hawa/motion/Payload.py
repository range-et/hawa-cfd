class Payload(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)

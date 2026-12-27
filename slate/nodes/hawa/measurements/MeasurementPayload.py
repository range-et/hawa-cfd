class MeasurementPayload(Payload):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False, revalidate_instances='always')

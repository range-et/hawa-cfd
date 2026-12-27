class Window(MeasurementPayload):
    start_s: NonNegative
    end_s: Positive
    minimum_samples: Annotated[StrictInt, Field(ge=4, le=100000)]
    stationarity_absolute_coefficient_tolerance: NonNegative

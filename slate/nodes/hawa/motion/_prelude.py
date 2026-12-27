Vector = Annotated[List[StrictFloat], Field(min_length=3, max_length=3)]
NonNegative = Annotated[StrictFloat, Field(ge=0)]
Positive = Annotated[StrictFloat, Field(gt=0)]

class Coefficients(Payload):
    CL: StrictFloat = Field(allow_inf_nan=False)
    CD: StrictFloat = Field(allow_inf_nan=False)

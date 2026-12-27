class Candidate(Payload):
    candidate_id: StrictStr = Field(min_length=1)
    angle_deg: StrictFloat = Field(allow_inf_nan=False)
    speed_m_s: StrictFloat = Field(gt=0, allow_inf_nan=False)
    geometry_hash: StrictStr = Field(min_length=1)
    case_hash: StrictStr = Field(min_length=1)

class SweepResult(Payload):
    identity: Identity
    quality: Literal['accepted', 'warning', 'rejected']
    window_valid: StrictBool
    stationarity_passed: StrictBool
    coefficients: Coefficients

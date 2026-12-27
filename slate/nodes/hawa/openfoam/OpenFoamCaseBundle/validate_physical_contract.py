@model_validator(mode='after')
def validate_physical_contract(self) -> OpenFoamCaseBundle:
    _validate_bundle_boundaries(self)
    _validate_bundle_probes(self)
    return self

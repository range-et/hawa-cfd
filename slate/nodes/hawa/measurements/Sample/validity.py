@model_validator(mode='after')
def validity(self) -> Sample:
    if self.valid:
        if self.force_world_n is None or self.torque_world_nm is None or self.reason:
            raise ValueError('Valid samples require vectors and an empty reason')
    elif self.force_world_n is not None or self.torque_world_nm is not None or not self.reason:
        raise ValueError('Invalid samples require null vectors and a reason')
    return self

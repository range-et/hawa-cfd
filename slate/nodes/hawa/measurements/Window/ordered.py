@model_validator(mode='after')
def ordered(self) -> Window:
    if self.end_s <= self.start_s:
        raise ValueError('Window end must be after start')
    return self

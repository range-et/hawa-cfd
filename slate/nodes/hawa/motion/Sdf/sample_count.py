@model_validator(mode='after')
def sample_count(self) -> Sdf:
    if math.prod(self.shape) > 200000:
        raise ValueError('SDF shape exceeds 200000 samples')
    if len(self.values) != math.prod(self.shape):
        raise ValueError('SDF values must match its shape')
    return self

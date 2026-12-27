@model_validator(mode='after')
def nonzero_axis(self) -> Motion:
    if np.linalg.norm(self.axis) < 1e-12:
        raise ValueError('Motion axis cannot be zero')
    return self

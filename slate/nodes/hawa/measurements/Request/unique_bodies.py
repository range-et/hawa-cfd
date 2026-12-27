@model_validator(mode='after')
def unique_bodies(self) -> Request:
    ids = [body.body_id for body in self.bodies]
    if len(set(ids)) != len(ids):
        raise ValueError('Body IDs must be unique')
    if self.load_axis_world is not None:
        unit_vector(self.load_axis_world)
    return self

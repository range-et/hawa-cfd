@model_validator(mode='after')
def attachment(self) -> Probe:
    attached = [self.body_id, self.surface_point_world_m, self.outward_normal_world, self.offset_m]
    if any(v is not None for v in attached):
        if any(v is None for v in attached):
            raise ValueError('A surface tap requires body, surface point, normal and offset')
        normal = unit_vector(self.outward_normal_world)
        expected = np.asarray(self.surface_point_world_m) + self.offset_m * normal
        if not np.allclose(self.position_world_m, expected, rtol=0.0, atol=1e-10):
            raise ValueError('Tap position must match its explicit offset')
    return self

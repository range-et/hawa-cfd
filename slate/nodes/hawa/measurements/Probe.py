class Probe(MeasurementPayload):
    probe_id: Identifier
    position_world_m: Vector
    body_id: Optional[Identifier] = None
    surface_point_world_m: Optional[Vector] = None
    outward_normal_world: Optional[Vector] = None
    offset_m: Optional[Positive] = None

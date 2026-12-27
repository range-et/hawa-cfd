@model_validator(mode='after')
def axes(self) -> References:
    drag = unit_vector(self.drag_axis_world)
    lift = unit_vector(self.lift_axis_world)
    if abs(float(drag @ lift)) > 1e-10:
        raise ValueError('Drag and lift axes must be perpendicular')
    q = 0.5 * self.density_kg_m3 * self.speed_m_s * self.speed_m_s
    products = np.asarray([q, q * self.area_m2, q * self.area_m2 * self.chord_m])
    if not np.isfinite(products).all() or np.any(products <= 0):
        raise ValueError('Reference products must be finite and nonzero')
    return self

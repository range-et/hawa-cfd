def __init__(self, flow: Any, mask: Any, axis: int) -> None:
    self.mask = mask
    velocities = np.asarray(flow.stencil.e)
    reflection = velocities.copy()
    reflection[:, axis] *= -1
    self.indices = [int(np.where(np.all(velocities == v, axis=1))[0][0]) for v in reflection]

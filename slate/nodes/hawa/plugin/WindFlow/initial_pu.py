def initial_pu(self) -> Any:
    import torch
    p = self.context.zero_tensor([1, *self.resolution])
    u = self.context.zero_tensor([3, *self.resolution])
    initial = self.spec.get('initial_velocity', [self.spec['speed'], 0.0, 0.0])
    for axis in range(3):
        u[axis] = initial[axis] * (~self.solid)
    return p, u

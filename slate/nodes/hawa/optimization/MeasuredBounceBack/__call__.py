def __call__(self, flow: Any) -> Any:
    force = flow.context.zero_tensor([3])
    for i, e, mask in self.links:
        incoming = 2 * flow.f[i][mask].sum()
        for axis, value in enumerate(e):
            if value:
                force[axis] += int(value) * incoming
    self.history.append(force.detach().clone())
    return super().__call__(flow)

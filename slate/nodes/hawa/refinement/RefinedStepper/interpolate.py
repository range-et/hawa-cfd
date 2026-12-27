def interpolate(self, value: torch.Tensor) -> torch.Tensor:
    for axis, (indices, weights) in enumerate(self.maps, 1):
        shape = [1] * value.ndim
        shape[axis] = indices.shape[1]
        value = sum(torch.index_select(value, axis, indices[j]) * weights[j].reshape(shape) for j in range(4))
    return value

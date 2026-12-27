def _radial_distance(vector: torch.Tensor, radius: float) -> torch.Tensor:
    squared = vector[..., 0] * vector[..., 0]
    for axis in range(1, vector.shape[-1]):
        squared = squared + vector[..., axis] * vector[..., axis]
    r = torch.tensor(radius, dtype=vector.dtype, device=vector.device)
    return (squared - r * r) / (torch.sqrt(squared) + r)

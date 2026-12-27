def _rotate(vector: torch.Tensor, matrix: torch.Tensor) -> torch.Tensor:
    # Compute weighted sum of matrix columns using vector components
    result = vector[..., 0, None] * matrix[0] + vector[..., 1, None] * matrix[1]
    result = result + vector[..., 2, None] * matrix[2]
    return result

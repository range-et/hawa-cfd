def van_driest_factor(wall_distance: Any, friction_velocity: Any, viscosity: float, a_plus: float = 26.0) -> Any:
    # Validate viscosity and a_plus
    if not isinstance(viscosity, (int, float)) or isinstance(viscosity, bool) or not math.isfinite(viscosity) or viscosity <= 0:
        raise ValueError('viscosity and a_plus must be positive finite numbers')
    if not isinstance(a_plus, (int, float)) or isinstance(a_plus, bool) or not math.isfinite(a_plus) or a_plus <= 0:
        raise ValueError('viscosity and a_plus must be positive finite numbers')
    
    # Convert wall_distance to tensor
    y = torch.as_tensor(wall_distance, dtype=torch.float64) if not isinstance(wall_distance, torch.Tensor) else wall_distance
    
    # Convert friction_velocity to tensor with matching dtype and device
    u_tau = torch.as_tensor(friction_velocity, dtype=y.dtype, device=y.device) if not isinstance(friction_velocity, torch.Tensor) else friction_velocity.to(dtype=y.dtype, device=y.device)
    
    # Validate y and u_tau
    if not bool((y >= 0).all()) or not bool((u_tau >= 0).all()) or not bool(torch.isfinite(u_tau).all()):
        raise ValueError('wall_distance and friction_velocity must be nonnegative (and friction_velocity finite)')
    
    # Compute y_plus
    y_plus = torch.where(torch.isinf(y), torch.full_like(y, float('inf')), y * u_tau / float(viscosity))
    
    # Compute Van Driest factor
    return 1.0 - torch.exp(-y_plus / float(a_plus))

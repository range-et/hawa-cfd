def __init__(self, tau: Any, smagorinsky_constant: Any = 0.17, a_plus: Any = 26.0, dx: Any = 1.0, viscosity: Any = 1.0, solid: Any = None) -> None:
    # Validate tau
    if isinstance(tau, bool) or not (isinstance(tau, (int, float)) and math.isfinite(tau)):
        raise ValueError('Smagorinsky requires tau > 0.5')
    if tau <= 0.5:
        raise ValueError('Smagorinsky requires tau > 0.5')
    
    # Validate smagorinsky_constant
    if isinstance(smagorinsky_constant, bool) or not (isinstance(smagorinsky_constant, (int, float)) and math.isfinite(smagorinsky_constant)):
        raise ValueError('Smagorinsky constant must be finite and nonnegative')
    if smagorinsky_constant < 0:
        raise ValueError('Smagorinsky constant must be finite and nonnegative')
    
    # Validate a_plus
    if isinstance(a_plus, bool) or not (isinstance(a_plus, (int, float)) and math.isfinite(a_plus)):
        raise ValueError('a_plus, dx, and viscosity must be positive finite numbers')
    if a_plus <= 0:
        raise ValueError('a_plus, dx, and viscosity must be positive finite numbers')
    
    # Validate dx
    if isinstance(dx, bool) or not (isinstance(dx, (int, float)) and math.isfinite(dx)):
        raise ValueError('a_plus, dx, and viscosity must be positive finite numbers')
    if dx <= 0:
        raise ValueError('a_plus, dx, and viscosity must be positive finite numbers')
    
    # Validate viscosity
    if isinstance(viscosity, bool) or not (isinstance(viscosity, (int, float)) and math.isfinite(viscosity)):
        raise ValueError('a_plus, dx, and viscosity must be positive finite numbers')
    if viscosity <= 0:
        raise ValueError('a_plus, dx, and viscosity must be positive finite numbers')
    
    # Store attributes
    self.tau = float(tau)
    self.constant = float(smagorinsky_constant)
    self.a_plus = float(a_plus)
    self.dx = float(dx)
    self.viscosity = float(viscosity)
    self.tau_eff = float(tau)
    
    # Compute wall distance if solid provided
    if solid is not None:
        self.wall_distance_np = wall_distance_field(solid, float(dx))
    else:
        self.wall_distance_np = None

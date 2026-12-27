def naca(code: Any, count: int = 161, closed: bool = True) -> Dict[str, Any]:
    # Validate and normalize code
    code = str(code).upper().replace('NACA', '').strip()
    if len(code) != 4 or not code.isdigit():
        raise ValueError('Use a four-digit NACA designation')
    
    # Validate count
    if not isinstance(count, int) or not (21 <= count <= 2001):
        raise ValueError('Point count must be 21..2001')
    
    # Parse parameters
    m = int(code[0]) / 100.0
    p = int(code[1]) / 10.0
    t = int(code[2:]) / 100.0
    
    # Validate parameters
    if t <= 0.0:
        raise ValueError('Invalid NACA thickness or camber position')
    if m > 0.0 and p == 0.0:
        raise ValueError('Invalid NACA thickness or camber position')
    
    # Cosine clustering
    n_half = (count + 1) // 2
    x = (1.0 - np.cos(np.linspace(0.0, np.pi, n_half))) / 2.0
    
    # Thickness distribution - EXACT formula with 5.0 * t multiplier
    yt = 5.0 * t * (0.2969 * np.sqrt(x) - 0.126 * x - 0.3516 * x**2 + 0.2843 * x**3 - (0.1036 if closed else 0.1015) * x**4)
    
    # Camber line and slope
    if m > 0.0:
        yc = np.where(x <= p,
                      m / p**2 * (2 * p * x - x**2),
                      m / (1 - p)**2 * ((1 - 2 * p) + 2 * p * x - x**2))
        dy_dx = np.where(x <= p,
                         2 * m / p**2 * (p - x),
                         2 * m / (1 - p)**2 * (p - x))
    else:
        yc = np.zeros_like(x)
        dy_dx = np.zeros_like(x)
    
    # Apply thickness normal rotation
    theta = np.arctan(dy_dx)
    xu = x - yt * np.sin(theta)
    yu = yc + yt * np.cos(theta)
    xl = x + yt * np.sin(theta)
    yl = yc - yt * np.cos(theta)
    
    # Concatenate coordinates
    x_coords = np.concatenate([xu[::-1], xl[1:]])
    y_coords = np.concatenate([yu[::-1], yl[1:]])
    coords = list(zip(x_coords.tolist(), y_coords.tolist()))
    
    return {
        'name': 'NACA ' + code,
        'coordinates': coords,
        'source': 'Generated NACA four-digit formula',
        'closed_trailing_edge': closed
    }

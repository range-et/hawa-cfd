def validate_case(spec: Any) -> None:
    import sys, types, numpy as np
    import math
    from typing import Any

    if not isinstance(spec, dict):
        raise ValueError('Native data supports only self-contained stationary native 3D cases')
    allowed = {
        'kind', 'label', 'hawa_block_width', 'shape', 'origin', 'origin_m',
        'spacing', 'dx', 'speed', 'viscosity', 'density', 'mach',
        'collision', 'boundaries', 'solid', 'wall_links', 'basis',
        'time_origin_seconds', 'memory_limit_mb'
    }
    if set(spec) - allowed:
        raise ValueError('Native data supports only self-contained stationary native 3D cases')
    if not {'shape', 'dx', 'speed', 'viscosity'}.issubset(spec):
        raise ValueError('Native data supports only self-contained stationary native 3D cases')

    # Lazy imports
    import hawa.plugin as _plugin
    import hawa.boundary_data as _bd

    # Check case
    _plugin.check_case(spec)

    # Basis must be identity
    basis = spec.get('basis', np.eye(3).tolist())
    if basis != np.eye(3).tolist():
        raise ValueError('Native data requires an axis-aligned case')

    # Get geometry origin
    origin, _, _ = _bd.geometry(spec)

    # Validate origin_m if present
    if 'origin_m' in spec:
        if not np.allclose(np.asarray(spec['origin_m'], float), origin, rtol=1e-12, atol=1e-12):
            raise ValueError('Native case physical and model origins disagree')

    # Validate wall_links if present
    if 'wall_links' in spec and spec['wall_links']:
        links = np.asarray(spec['wall_links'], float)
        if (links.ndim != 2 or links.shape[1] != 3 or not np.isfinite(links).all() or
            np.any(links[:, :2] != np.floor(links[:, :2])) or
            np.any(links[:, 0] < 1) or np.any(links[:, 0] >= 19) or
            np.any(links[:, 1] < 0) or np.any(links[:, 1] >= math.prod(spec['shape'])) or
            np.any(links[:, 2] <= 0) or np.any(links[:, 2] > 1)):
            raise ValueError('Invalid native wall links')

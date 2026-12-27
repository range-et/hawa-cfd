def grid_key(spec: Dict[str, Any]) -> Dict[str, Any]:
    o, b, dx = geometry(spec)
    return {
        'shape': list(spec['shape']),
        'origin_m': o.tolist(),
        'basis': b.tolist(),
        'dx_m': dx
    }

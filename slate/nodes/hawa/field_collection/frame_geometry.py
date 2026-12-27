def frame_geometry(spec: Dict[str, Any]) -> Tuple[np.ndarray, np.ndarray, float]:
    return geometry(dict(spec, dx=spec.get('physical_dx', spec.get('dx', 1.0)), spacing=spec.get('spacing', spec.get('dx', 1.0))))

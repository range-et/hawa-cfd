def solid_mask(spec: Dict[str, Any]) -> np.ndarray:
    import numpy as np
    value = np.zeros(spec['shape'], bool)
    value.flat[spec.get('solid', [])] = True
    return value

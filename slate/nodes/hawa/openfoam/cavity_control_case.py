def cavity_control_case(n: Any = 64, reynolds: float = 10.0, mach: float = 0.05) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    if type(n) is not int or n < 16:
        raise ValueError('n must be an integer >= 16')
    if reynolds <= 0 or mach <= 0:
        raise ValueError('reynolds and mach must be positive')
    bundle = _cavity_bundle(n, reynolds)
    validate_bundle(bundle)
    return {'resolution': n, 'reynolds_number': float(reynolds), 'mach_number': float(mach)}, bundle

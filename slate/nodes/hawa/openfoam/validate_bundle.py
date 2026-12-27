def validate_bundle(data: Any) -> Any:
    import hawa.motion as _motion
    return _motion.check(OpenFoamCaseBundle, data, 'OpenFOAM case bundle')

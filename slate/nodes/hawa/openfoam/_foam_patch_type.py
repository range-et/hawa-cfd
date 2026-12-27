def _foam_patch_type(face: str, cond: Dict[str, Any], dimensions: int) -> str:
    ctype = cond['type']
    if dimensions == 2 and face in ('z-', 'z+'):
        return 'empty'
    if ctype == 'wall':
        return 'wall'
    if ctype == 'periodic':
        return 'cyclic'
    return 'patch'

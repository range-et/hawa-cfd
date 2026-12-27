FACES = ('x-', 'x+', 'y-', 'y+', 'z-', 'z+')

def conditions(spec: Dict[str, Any]) -> List[Dict[str, Any]]:
    data = spec.get('boundary_set')
    if not isinstance(data, dict) or data.get('schema') != 1:
        raise ValueError('Boundary set requires schema 1')
    patches = data.get('patches')
    if not isinstance(patches, list) or len(patches) != 6:
        raise ValueError('Boundary set must cover each of six faces exactly once')
    by_face: Dict[str, Dict[str, Any]] = {}
    names: Set[str] = set()
    for p in patches:
        face, pid, c = _validate_patch(p, spec, set(by_face), names)
        by_face[face] = c
        names.add(pid)
    return [by_face[f] for f in FACES]

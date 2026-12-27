def active_faces(spec: Dict[str, Any]) -> List[str]:
    if spec.get('neutral_precursor', {}).get('mode') != 'external':
        raise ValueError('BoundarySeries v2 requires a neutral external child with velocity/open patches')
    patches = spec.get('boundary_set', {}).get('patches', [])
    faces = [f for f in FACES if any(p.get('face') == f and p.get('condition', {}).get('type') in ('velocity', 'open') for p in patches)]
    if not faces:
        raise ValueError('BoundarySeries v2 requires a neutral external child with velocity/open patches')
    return faces

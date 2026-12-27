def _owner_and_donors(spec: Dict[str, Any], cs: List[Dict[str, Any]], shape: Tuple[int, int, int]) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    solid = np.zeros(shape, bool)
    solid.flat[spec.get('solid', [])] = True
    owner = np.full(shape, -1, dtype=np.int8)
    for kinds in (('velocity', 'pressure', 'open'), ('slip',), ('wall',)):
        for face, c in enumerate(cs):
            if c['type'] in kinds:
                sl = [slice(None)] * 3
                sl[face // 2] = -1 if face % 2 else 0
                owner[tuple(sl)] = face
    owner[solid] = -1
    _validate_edge_compatibility(spec, cs, owner)
    indices = np.flatnonzero(owner >= 0)
    coords = np.array(np.unravel_index(indices, shape)).T
    donor = coords.copy()
    for a, n in enumerate(shape):
        if cs[2 * a]['type'] != 'periodic':
            donor[coords[:, a] == 0, a] = 1
        if cs[2 * a + 1]['type'] != 'periodic':
            donor[coords[:, a] == n - 1, a] = n - 2
    donors = np.ravel_multi_index(donor.T, shape)
    if np.any(solid.flat[donors]):
        raise ValueError('Boundary reconstruction donor is solid; enlarge the window or refine geometry')
    if spec.get('wall_links'):
        links = np.asarray(spec['wall_links'])
        sites = links[:, 1].astype(int)
        if np.any(owner.flat[sites] >= 0) or np.isin(sites, donors).any():
            raise ValueError('Curved-wall corrections overlap NEE boundary nodes; add clearance')
    return solid, owner, indices, donors

def velocity_plane(spec: Dict[str, Any], face: int, c: Dict[str, Any]) -> np.ndarray:
    shape = spec['shape']
    axis = face // 2
    v = np.broadcast_to(
        np.asarray(c.get('velocity', [0.0, 0.0, 0.0]))[:, None, None],
        (3, *[n for a, n in enumerate(shape) if a != axis])
    ).copy()
    if c.get('profile') == 'parabolic':
        a = [i for i in range(3) if i != axis].index(c['profile_axis'])
        coordinate = np.linspace(0, 1, v.shape[a + 1])
        weights = 4 * coordinate * (1 - coordinate)
        sizes = [1, 1, 1]
        sizes[a + 1] = len(weights)
        v *= weights.reshape(sizes)
    return v

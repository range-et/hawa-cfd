def _validate_payload_arrays(populations: np.ndarray, meta: Dict[str, Any], means: Dict[str, Any], spec: Dict[str, Any]) -> None:
    if populations.dtype != np.dtype('float32') or populations.shape != (19, *spec['shape']):
        raise ValueError('Native populations require finite float32 D3Q19 data and positive density')
    if not np.isfinite(populations).all() or not np.isfinite(populations.sum(axis=0)).all() or np.any(populations.sum(axis=0) <= 0):
        raise ValueError('Native populations require finite float32 D3Q19 data and positive density')
    if type(meta['initial_mass']) not in (int, float) or not math.isfinite(meta['initial_mass']) or meta['initial_mass'] <= 0:
        raise ValueError('Invalid native mass baseline or averaging state')
    if type(meta['samples']) is not int or not 0 <= meta['samples'] <= meta['iteration'] // 5:
        raise ValueError('Invalid native mass baseline or averaging state')
    expected_mean_keys = {'mean_u', 'mean_p', 'mean_rho'} if meta['samples'] else set()
    if set(means) != expected_mean_keys:
        raise ValueError('Invalid native mass baseline or averaging state')
    for name, array in means.items():
        if name == 'mean_u':
            expected_shape = (3, *spec['shape'])
        else:
            expected_shape = (1, *spec['shape'])
        if array.dtype != np.dtype('float32') or array.shape != expected_shape or not np.isfinite(array).all():
            raise ValueError('Invalid native mean field')
        if name == 'mean_rho' and np.any(array <= 0):
            raise ValueError('Invalid native mean field')

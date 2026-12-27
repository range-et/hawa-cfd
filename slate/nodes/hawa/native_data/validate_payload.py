def validate_payload(populations: np.ndarray, meta: Any, means: Dict[str, Any]) -> None:
    import hawa.plugin as _plugin
    import hawa.quality as _quality

    keys = {'schema', 'artifact_id', 'case', 'case_hash', 'iteration', 'local_time', 'time_origin', 'absolute_time',
            'source_state', 'source_session', 'quality', 'native_settings', 'attribution', 'population_storage',
            'hawa_version', 'samples', 'initial_mass'}
    if not isinstance(meta, dict) or set(meta) != keys:
        raise ValueError('Invalid native data metadata keys')
    if meta['schema'] != SCHEMA or meta['population_storage'] != 'f':
        raise ValueError('Unsupported native data metadata schema')

    validate_case(meta['case'])
    spec = meta['case']
    if meta['case_hash'] != _plugin.case_key(spec):
        raise ValueError('Invalid native data capture identity')
    if not isinstance(meta['iteration'], int) or meta['iteration'] < 0:
        raise ValueError('Invalid native data capture identity')
    for field in ('artifact_id', 'source_session', 'hawa_version'):
        if not isinstance(meta[field], str) or not meta[field]:
            raise ValueError('Invalid native data capture identity')
    if meta['source_state'] not in ('ready', 'paused', 'completed'):
        raise ValueError('Invalid native data capture identity')

    for field in ('local_time', 'time_origin', 'absolute_time'):
        v = meta[field]
        if type(v) not in (int, float) or not math.isfinite(v) or v < 0:
            raise ValueError('Invalid native data time')

    expected_time = meta['iteration'] * spec['dx'] * spec.get('mach', 0.05) / (math.sqrt(3) * spec.get('speed', 1))
    if not math.isclose(meta['local_time'], expected_time, rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError('Native data time does not match the case and iteration')
    if meta['time_origin'] != spec.get('time_origin_seconds', 0.0):
        raise ValueError('Native data time does not match the case and iteration')
    if meta['absolute_time'] != meta['local_time'] + meta['time_origin']:
        raise ValueError('Native data time does not match the case and iteration')

    _validate_payload_arrays(populations, meta, means, spec)

    q = meta['quality']
    if not isinstance(q, dict):
        raise ValueError('Invalid native data quality history')
    if q.get('policy') != 'hawa-low-mach-v1':
        raise ValueError('Invalid native data quality history')
    if q.get('status') not in ('within-tested-envelope', 'warning', 'rejected'):
        raise ValueError('Invalid native data quality history')
    if type(q.get('iteration')) is not int or q['iteration'] != meta['iteration']:
        raise ValueError('Invalid native data quality history')
    if type(q.get('time_seconds')) not in (int, float):
        raise ValueError('Invalid native data quality history')
    if not math.isclose(q.get('time_seconds', -1), meta['local_time'], rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError('Invalid native data quality history')
    _quality.validate_provenance(q, meta['iteration'])

    if not isinstance(meta['native_settings'], dict):
        raise ValueError('native_settings must be a caller-declared object')

    _validate_context(meta['attribution'])
    _freeze_json(meta)

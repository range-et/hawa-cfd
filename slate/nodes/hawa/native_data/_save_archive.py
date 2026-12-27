def _save_archive(session: Any, request: Dict[str, Any], checkpoint: Any = None) -> Dict[str, Any]:
    import hawa.plugin as _plugin
    if checkpoint is None:
        checkpoint = lambda _n: None
    request, attribution = _validate_save_request(request)
    path = Path(os.path.abspath(request['path']))
    key = str(path.resolve()).casefold()
    with DESTINATION_LOCK:
        if key in DESTINATIONS:
            raise ValueError('Destination is already being exported')
        DESTINATIONS.add(key)
    try:
        checkpoint(0)
        with session.lock:
            expected = {'case_hash': session.key, 'iteration': session.flow.i, 'state': session.state}
            if (request.get('session') != session.id or
                request.get('expected') != expected or
                session.state not in ('ready', 'paused', 'completed') or
                (session.thread is not None and session.thread.is_alive())):
                raise ValueError('Native save requires the exact stopped source; refresh and retry')
            populations = session.flow.f.detach().cpu().numpy().copy()
            means = {name: getattr(session, name).detach().cpu().numpy().copy()
                     for name in ('mean_u', 'mean_p', 'mean_rho')} if session.samples else {}
            local = float(session.flow.units.convert_time_to_pu(session.flow.i))
            origin = session.spec.get('time_origin_seconds', 0.0)
            meta = _freeze_json(dict(
                schema='hawa-native-data-1',
                artifact_id=str(uuid.uuid4()),
                case=session.spec,
                case_hash=_plugin.case_key(session.spec),
                iteration=session.flow.i,
                local_time=local,
                time_origin=origin,
                absolute_time=origin + local,
                source_state=session.state,
                source_session=session.id,
                quality=session.quality,
                native_settings=request.get('native_settings', {}),
                attribution=attribution,
                population_storage='f',
                hawa_version=__version__,
                samples=session.samples,
                initial_mass=session.initial_mass
            ))
        validate_payload(populations, meta, means)
        _write_archive_file(path, populations, meta, means, checkpoint)
        return {'path': str(path), 'format': 'npz', 'schema': 'hawa-native-data-1', 'metadata': meta}
    finally:
        with DESTINATION_LOCK:
            DESTINATIONS.discard(key)

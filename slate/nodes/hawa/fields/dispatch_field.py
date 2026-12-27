def dispatch_field(request: Dict[str, Any], session: Any = None, checkpoint: Any = None) -> Dict[str, Any]:
    if checkpoint is None:
        checkpoint = lambda _n: None
    action = request['action']
    if request.get('frames') is not None:
        import hawa.field_collection as _fc
        return _fc.dispatch_collection(request, checkpoint)
    if action == 'capture':
        return capture(session, request.get('mean', False))
    if action == 'load':
        return store(*read_frame(request['path']))
    fields, meta = get(request['frame'])
    spec = meta['case']
    name = request.get('field', 'speed')
    if action == 'save':
        return _save_frame_file(fields, meta, request['path'], checkpoint)
    if action == 'trace':
        return {**trace(fields, request['seeds'], request.get('steps', 200), request.get('step', 0.4), request.get('direction', 1), name, spec, checkpoint), **meta}
    if action == 'plane':
        import hawa.field_collection as _fc
        view = _fc.FieldCollection.lattice(fields, meta, name, checkpoint)
        points = [list(p) + [0.0] * (3 - len(p)) for p in request['points']]
        values, valid, _, _ = view.sample(points)
        return {'values': values.tolist(), 'valid': valid.tolist(), **view.plane(points, request['shape'], request.get('levels', [])), **view.meta}
    if action == 'sample':
        if len(request['points']) > 10000:
            raise ValueError('At most 10000 samples')
        values, valid = sample_scalar(fields, request['points'], name, spec)
        return {'values': values, 'valid': valid, **meta}
    if action == 'isosurface':
        return {**isosurface(scalar(fields, name, spec), request['level'], validity_mask(fields, name), request.get('stride', 1), checkpoint=checkpoint), **meta}
    if action == 'contours':
        values, valid = sample_scalar(fields, request['points'], name, spec)
        return {'lines': contours(request['points'], values, valid, request['shape'], request['levels'], checkpoint), **meta}
    raise ValueError('Unknown field operation')

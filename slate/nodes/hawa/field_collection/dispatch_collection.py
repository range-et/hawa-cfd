def dispatch_collection(request: Dict[str, Any], checkpoint: Any = None) -> Dict[str, Any]:
    if checkpoint is None:
        checkpoint = lambda _n: None
    view = FieldCollection(request['frames'], request.get('field', 'speed'), checkpoint)
    action = request['action']
    if action in ('sample', 'plane', 'contours'):
        values, valid, velocity, owner = view.sample(request['points'])
        result = dict(
            values=values.tolist(),
            valid=valid.tolist(),
            velocity=velocity.tolist(),
            domain_index=owner.tolist()
        )
        if action != 'sample':
            result.update(view.plane(request['points'], request['shape'], request.get('levels', [])))
    elif action == 'trace':
        result = view.trace(
            request['seeds'],
            request.get('steps', 200),
            request.get('step', 0.4),
            request.get('direction', 1)
        )
    elif action == 'isosurface':
        result = view.isosurface(request['level'], request.get('stride', 1))
    else:
        raise ValueError('Multi-domain views support sample, plane, contours, trace and isosurface')
    return dict(result, **view.meta)

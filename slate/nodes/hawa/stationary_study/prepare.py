def prepare(request: Any, checkpoint: Any) -> Dict[str, Any]:
    entries = {}
    base = request['case']
    domain = dict(shape=base['shape'], dx=base['dx'], origin_world_m=base.get('origin', [0.0, 0.0, 0.0]))
    pivot = np.asarray(request['pivot_world_m'])
    vertices = np.asarray(request['geometry']['vertices_m'])
    for index, point in enumerate(request['operating_points']):
        checkpoint(0)
        cid, entry = _prepare_candidate(index, point, request, domain, pivot, vertices, checkpoint)
        entries[cid] = entry
    return entries

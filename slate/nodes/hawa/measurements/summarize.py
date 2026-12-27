def summarize(request: Any, samples: Any) -> Dict[str, Any]:
    req = validate_request(request)
    if not isinstance(samples, list) or not samples or len(samples) > 100000 * len(req.bodies):
        raise ValueError('A bounded nonempty sample list is required')
    parsed = [check(Sample, sample, 'Sample') for sample in samples]
    ids = [b.body_id for b in req.bodies]
    if any(s.identity != req.identity or s.body_id not in ids for s in parsed):
        raise ValueError('Sample identity/body does not match the request')
    results = [_summarize_body(req, body, parsed) for body in req.bodies]
    return finite_result(dict(
        schema=SCHEMA,
        identity=req.identity.model_dump(),
        references=req.references.model_dump(),
        window=req.window.model_dump(),
        bodies=results,
        usable=all(r['usable'] for r in results),
        statistic='equal-weight population standard deviation; not confidence bounds'
    ))

def canonical(spec: Any) -> str:
    return json.dumps(spec, sort_keys=True, separators=(',', ':'), allow_nan=False)

def finite_result(value: Any) -> Any:
    return json.loads(json.dumps(value, allow_nan=False))

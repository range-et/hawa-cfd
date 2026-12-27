def _freeze_json(value: Any) -> Any:
    try:
        return json.loads(json.dumps(value, allow_nan=False))
    except (ValueError, TypeError) as e:
        raise ValueError("Non-JSON or non-finite value") from e

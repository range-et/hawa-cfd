def _validate_context(value: Any) -> Dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError('Native data context requires a case ID and nonnegative integer stamps')
    allowed_keys = {'case_id', 'revision', 'generation', 'version'}
    if set(value) - allowed_keys:
        raise ValueError('Native data context requires a case ID and nonnegative integer stamps')
    for k, v in value.items():
        if k == 'case_id' and (not isinstance(v, str) or not v):
            raise ValueError('Native data context requires a case ID and nonnegative integer stamps')
        if k != 'case_id' and (type(v) is not int or v < 0):
            raise ValueError('Native data context requires a case ID and nonnegative integer stamps')
    return _freeze_json(value)

def check(model: Any, payload: Any, label: str) -> Any:
    try:
        return model.model_validate(payload)
    except ValidationError as error:
        first = error.errors()[0]
        where = '.'.join(str(part) for part in first['loc'])
        reason = str(first['ctx']['error']) if first['type'] == 'value_error' else first['msg']
        raise ValueError(label + (' ' + where if where else '') + ': ' + reason) from error

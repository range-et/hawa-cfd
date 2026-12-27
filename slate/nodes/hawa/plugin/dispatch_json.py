def dispatch_json(text: str) -> str:
    try:
        return json.dumps({'ok': True, 'result': dispatch(json.loads(text))}, allow_nan=False)
    except Exception as exc:
        return json.dumps({'ok': False, 'error': str(exc), 'type': type(exc).__name__})

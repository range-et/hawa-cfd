def dispatch_v06_json(payload: str) -> str:
    """JSON wrapper for dispatch_v06."""
    try:
        data = json.loads(payload)
        return json.dumps({"ok": True, "result": dispatch_v06(data)}, allow_nan=False)
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)})

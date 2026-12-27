def geometry_type(value: Any) -> Optional[str]:
    if isinstance(value, dict):
        return value.get('type')
    return None

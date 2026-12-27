def sample_scalar(fields: Dict[str, Any], points: Any, name: str, spec: Dict[str, Any]) -> Tuple[List[float], List[bool]]:
    from hawa.plugin import sample_arrays
    values = scalar(fields, name, spec)
    proxy = {**fields, 'pressure': values, 'solid': validity_mask(fields, name)}
    rows = sample_arrays(proxy, points)
    return [r['pressure'] if r else 0.0 for r in rows], [r is not None for r in rows]

def check_example_budget(estimated_mb: float, spec: Dict[str, Any]) -> float:
    limit_mb = float(spec.get('memory_limit_mb', 1024))
    if estimated_mb > limit_mb:
        raise ValueError('Example allocation {:.0f} MiB exceeds the {:.0f} MiB case memory budget; reduce size or raise memory_limit_mb'.format(estimated_mb, limit_mb))
    return limit_mb

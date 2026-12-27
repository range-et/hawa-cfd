def numerical_quality(q: Dict[str, Any]) -> bool:
    return (q.get('policy') == 'hawa-low-mach-v1' and
            q.get('status') == 'within-tested-envelope' and
            q.get('finite', True) and
            q.get('positive_density', True))

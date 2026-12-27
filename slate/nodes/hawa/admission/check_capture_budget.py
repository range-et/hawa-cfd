def check_capture_budget(spec: Dict[str, Any], reserve_mb: int) -> Dict[str, Any]:
    report = estimate_case_budget(spec)
    limit_mb = report['memory_limit_mb']
    total_mb = report['estimated_peak_mb'] + (0.0 if spec.get('boundary_field') else reserve_mb)
    if total_mb > limit_mb:
        raise ValueError(
            'Estimated peak allocation {:.0f} MiB (including {} MiB boundary series reserve) exceeds the {:.0f} MiB case budget; increase dx, shrink the domain, or raise memory_limit_mb'.format(
                total_mb, reserve_mb, limit_mb
            )
        )
    return report

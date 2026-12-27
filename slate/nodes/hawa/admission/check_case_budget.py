def check_case_budget(estimated_bytes: int, spec: Dict[str, Any], neutral: bool) -> Dict[str, Any]:
    limit_mb = int(spec.get('memory_limit_mb', 1024))
    estimated_peak_mb = estimated_bytes / (1024 ** 2)
    
    if estimated_bytes > limit_mb * (1024 ** 2):
        raise ValueError(
            'Estimated peak allocation {:.0f} MiB exceeds the {} MiB case budget; '
            'increase dx, shrink the domain, or raise memory_limit_mb'.format(
                estimated_peak_mb, limit_mb
            )
        )
    
    precursor_mode = spec.get('neutral_precursor', {}).get('mode')
    series_reserve_mb = 512 if (neutral and precursor_mode == 'external') else 64
    
    if spec.get('boundary_field'):
        estimated_with_series_mb = estimated_peak_mb
    else:
        estimated_with_series_mb = estimated_peak_mb + series_reserve_mb
    
    return {
        'estimated_peak_mb': estimated_peak_mb,
        'estimated_peak_with_series_mb': estimated_with_series_mb,
        'series_reserve_mb': series_reserve_mb,
        'memory_limit_mb': limit_mb
    }

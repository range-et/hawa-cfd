def check_refinement_budget(coarse_mb: float, fine_mb: float, limit_mb: float) -> None:
    combined_mb = coarse_mb + fine_mb
    if combined_mb > limit_mb:
        raise ValueError(
            'Combined coarse/fine memory {:.0f} MiB exceeds the {:.0f} MiB budget; increase dx, shrink the refinement region, or raise memory_limit_mb'.format(
                combined_mb, limit_mb
            )
        )
    return None

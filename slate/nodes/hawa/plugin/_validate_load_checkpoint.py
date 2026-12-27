def _validate_load_checkpoint(session: Any, data: Any) -> Tuple[Any, Any, Any, Any, Dict[str, Any]]:
    populations = data['populations']
    iteration = data['iteration']
    
    if str(data['spec']) != canonical(session.spec) or populations.shape != tuple(session.flow.f.shape):
        raise ValueError('Checkpoint belongs to a different case')
    
    if not np.isfinite(populations).all():
        raise ValueError('Checkpoint contains nonfinite populations')
    
    if iteration.shape != () or iteration.dtype.kind not in 'iu' or int(iteration) < 0:
        raise ValueError('Checkpoint iteration must be a nonnegative integer')
    
    expected_storage = 'g=f-w' if session.spec.get('neutral_precursor') else 'f'
    storage = str(data['population_storage']) if 'population_storage' in data else 'f'
    if storage != expected_storage:
        raise ValueError('Checkpoint population storage does not match the case')
    
    wall_reference = np.asarray(data['wall_reference']) if 'wall_reference' in data else np.empty(0)
    
    if session.spec.get('neutral_precursor'):
        expected = (3, *session.flow.resolution[:2])
        if wall_reference.size and (wall_reference.shape != expected or not np.isfinite(wall_reference).all()):
            raise ValueError('Invalid wall filter checkpoint state')
        if (session.spec['neutral_precursor'].get('wall_filter_seconds', 0) > 0 and 
            int(iteration) > 0 and not wall_reference.size):
            raise ValueError('Filtered wall checkpoint requires wall reference state')
    
    density = populations.sum(axis=0) + (1 if expected_storage == 'g=f-w' else 0)
    if not np.isfinite(density).all() or np.any(density <= 0):
        raise ValueError('Checkpoint density must be finite and positive')
    
    saved_quality = (json.loads(str(data['quality'])) if 'quality' in data 
                     else {'policy': 'hawa-low-mach-v1', 'status': 'warning', 
                           'reasons': ['Legacy checkpoint has no quality history'], 
                           'peak_sampled_lattice_mach': 0})
    
    if not isinstance(saved_quality, dict) or saved_quality.get('policy') != 'hawa-low-mach-v1':
        raise ValueError('Checkpoint quality history is invalid')
    if saved_quality.get('status') not in ('within-tested-envelope', 'warning', 'rejected'):
        raise ValueError('Checkpoint quality history is invalid')
    psm = saved_quality.get('peak_sampled_lattice_mach')
    if not isinstance(psm, (int, float)) or isinstance(psm, bool) or not math.isfinite(psm) or psm < 0.0:
        raise ValueError('Checkpoint quality history is invalid')
    
    from hawa.quality import validate_provenance
    validate_provenance(saved_quality, int(iteration))
    
    return populations, iteration, wall_reference, density, saved_quality

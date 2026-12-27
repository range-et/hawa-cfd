def _completed_result(result: Any, candidate: Dict[str, Any], generation: int) -> Tuple[str, str]:
    SweepResult.model_validate(result)
    identity = result['identity']
    expected = {
        'candidate_id': candidate['candidate_id'],
        'case_hash': candidate['case_hash'],
        'geometry_hash': candidate['geometry_hash'],
        'generation': generation
    }
    if any(identity[k] != v for k, v in expected.items()):
        raise ValueError('Completed measurement identity mismatch')
    if result['quality'] != 'accepted':
        return 'rejected', 'Measurement quality is ' + result['quality']
    if not result['window_valid']:
        return 'rejected', 'Measurement window is invalid or insufficient'
    if not result['stationarity_passed']:
        return 'rejected', 'Measurement stationarity criterion failed'
    return 'completed', ''

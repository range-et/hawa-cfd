def validate_candidates(candidates: Any) -> List[Dict[str, Any]]:
    if not isinstance(candidates, list):
        raise ValueError('Sweep requires 1..64 candidate descriptors')
    if not (1 <= len(candidates) <= 64):
        raise ValueError('Sweep requires 1..64 candidate descriptors')
    
    for c in candidates:
        if not isinstance(c, dict):
            raise ValueError('Candidate descriptors must be dictionaries')
        Candidate.model_validate(c)
        if any(not c[k].strip() for k in ('candidate_id', 'case_hash', 'geometry_hash')):
            raise ValueError('Candidate identities must not be blank')
    
    ids = [c['candidate_id'] for c in candidates]
    if len(ids) != len(set(ids)):
        raise ValueError('Candidate IDs must be unique')
    
    return deepcopy(candidates)

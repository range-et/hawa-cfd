def evaluate_atmosphere_delivery_checklist(gates: Any) -> Dict[str, Any]:
    required = ('numerical_precision', 'rough_wall_traction', 'long_window_stability', 'nested_transfer_stats', 'live_host_acceptance')
    valid_statuses = {'passed', 'failed', 'unmeasured', 're-scoped'}
    
    if not isinstance(gates, dict):
        raise ValueError('gates must be a dict with valid delivery gate names')
    
    if not set(gates).issubset(set(required)):
        raise ValueError('gates must be a dict with valid delivery gate names')
    
    for status in gates.values():
        if not isinstance(status, str) or status not in valid_statuses:
            raise ValueError('Invalid gate status')
    
    passed_gates = []
    failed_gates = []
    unmeasured_gates = []
    rescoped_gates = []
    
    for gate in required:
        status = gates.get(gate, 'unmeasured')
        if status == 'passed':
            passed_gates.append(gate)
        elif status == 'failed':
            failed_gates.append(gate)
        elif status == 'unmeasured':
            unmeasured_gates.append(gate)
        elif status == 're-scoped':
            rescoped_gates.append(gate)
    
    ready_for_qualification = (len(passed_gates) == len(required))
    
    return {
        'ready_for_qualification': ready_for_qualification,
        'passed_gates': passed_gates,
        'failed_gates': failed_gates,
        'unmeasured_gates': unmeasured_gates,
        'rescoped_gates': rescoped_gates
    }

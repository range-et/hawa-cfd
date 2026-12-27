def trace(fields: Dict[str, Any], seeds: Any, steps: Any = 200, step: Any = 0.4, direction: Any = 1, name: str = 'speed', spec: Any = None, checkpoint: Any = None) -> Dict[str, Any]:
    if len(seeds) > 2000 or not 1 <= steps <= 2000 or not 0.01 <= step <= 1 or direction not in (-1, 1):
        raise ValueError('Trace limits: 2000 seeds/steps, step .01..1, direction -1 or 1')
    if checkpoint is None:
        checkpoint = lambda _n: None
    from hawa.plugin import sample_arrays
    proxy = {**fields, 'pressure': scalar(fields, name, spec or {}), 'solid': validity_mask(fields, name)}
    def tangent(p):
        r = sample_arrays(fields, [p])[0]
        if r is None:
            return 'left_flow'
        if r['speed'] < 1e-10:
            return 'stalled'
        return np.asarray(r['velocity'])[:len(p)] * direction / r['speed']
    def colour(path):
        return [(r['pressure'], True) if r else (0.0, False) for r in sample_arrays(proxy, path)]
    return trace_result(seeds, lambda p: trace_seed(np.asarray(p, float), steps, step, tangent, checkpoint), colour)

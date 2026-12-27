def trace(self, seeds: Any, steps: Any = 200, step: Any = 0.4, direction: Any = 1) -> Dict[str, Any]:
    from hawa.fields import trace_result, trace_seed
    if len(seeds) > 2000 or type(steps) is not int or not 1 <= steps <= 2000 or not 0.01 <= step <= 1 or direction not in (-1, 1):
        raise ValueError('Trace limits: 2000 seeds/steps, step .01..1, direction -1 or 1')
    h = step * min(row['dx'] for row in self.rows) / self.dx
    def tangent(p):
        _, valid, u, _ = self.sample([p], 'display')
        speed = np.linalg.norm(u[0])
        if not valid[0]:
            return 'left_flow'
        return direction * u[0] / speed if speed > 1e-10 else 'stalled'
    def colour(path):
        values, valid, _, _ = self.sample(path)
        return list(zip(values.tolist(), valid.tolist()))
    return trace_result(seeds, lambda p: trace_seed(np.asarray(p, float), steps, h, tangent, self.checkpoint), colour)

def __call__(self, flow: Any) -> torch.Tensor:
    u, eq, pi, delta, neq = self._relaxation_state(flow)
    self.relaxation_margin = delta
    result = (eq - neq) + _relaxed_fraction(delta) * neq
    a = flow.context.convert_to_tensor(self.acceleration)[:, None, None, None]
    result += flow.equilibrium(flow, u=u + a) - eq
    return result

def run_refined(request: Dict[str, Any], checkpoint: Any) -> Dict[str, Any]:
    import sys, types, lettuce as lt, hawa.plugin as _plugin
    check_refinement(request)
    coarse_spec = request['case']
    fine_spec = request['fine_case']
    steps = request.get('steps', 200)
    lower = fine_spec['refinement_lower']
    upper = fine_spec['refinement_upper']
    checkpoint(0)
    coarse = _plugin.Session(coarse_spec, request.get('device', 'auto'))

    class PatchFlow(_plugin.WindFlow):
        @property
        def post_boundaries(self):
            return [lt.BounceBackBoundary(self.solid)]

    with coarse.lock:
        fine = PatchFlow(coarse.flow.context, fine_spec)
        fine_solver = lt.Simulation(fine, lt.BGKCollision(fine.units.relaxation_parameter_lu), [])
        coupled = RefinedStepper(coarse.solver, fine_solver, lower, upper)
        mask = coarse.flow.solid.cpu().numpy()
        halo = mask[tuple(slice(a - 1, b + 2) for a, b in zip(lower, upper))].copy()
        halo[tuple(slice(3, -3) for _ in lower)] = False
        if halo.any():
            raise ValueError('Move the refinement interface at least two coarse cells away from solids')
        initial = float(coupled.composite_mass().cpu())

    for step in range(coarse.flow.i, steps, 5):
        checkpoint(step)
        with coarse.lock:
            coupled(min(5, steps - step))
            coarse.backend.synchronize()
            for flow in (coarse.flow, fine):
                if not torch.isfinite(flow.f).all() or not (flow.rho() > 0.0).all():
                    raise RuntimeError('Refined simulation became unstable')

    checkpoint(steps)

    with coarse.lock:
        coarse_frame = _make_refined_frame(coarse.flow, coarse_spec, coarse.solver, lower, upper, True)
        fine_frame = _make_refined_frame(fine, fine_spec, fine_solver, lower, upper, False)
        final_mass = float(coupled.composite_mass().cpu())

    return dict(
        coarse_frame=coarse_frame,
        fine_frame=fine_frame,
        steps=steps,
        backend=coarse.backend.info(),
        relative_mass_change=final_mass / initial - 1,
        report='Experimental static 2:1 BGK coupling. Fine grid takes two steps per coarse step. Open-domain mass change includes inlet/outlet flux. No automatic moving refinement.'
    )

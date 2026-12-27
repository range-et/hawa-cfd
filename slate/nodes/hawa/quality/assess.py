def assess(session: Any) -> Dict[str, Any]:
    flow = session.flow
    with torch.no_grad():
        rho = flow.rho()[0]
        u = flow.u()
        solid = getattr(flow, 'solid', torch.zeros_like(rho, dtype=torch.bool))
        fluid = ~solid
        finite = bool(torch.isfinite(flow.f).all().cpu())
        positive = bool((rho[fluid] > 0).all().cpu())
        mach = torch.sqrt((u * u).sum(0)) * math.sqrt(3)
        valid = finite and positive and bool(fluid.any().cpu())
        maximum = float(mach[fluid].max().cpu()) if valid else None
        deviation = float((rho[fluid] - 1).abs().max().cpu()) if valid else None
        count = int(((mach > 0.15) & fluid).sum().cpu()) if valid else 0
        iteration = int(flow.i)
        time_seconds = float(flow.units.convert_time_to_pu(flow.i))
        old = getattr(session, 'quality', {})
        worst, state, reasons, trigger, peaks = _envelope_status(valid, maximum, deviation, iteration, time_seconds, old)
        flux, backflow = _boundary_flux_and_backflow(session, flow, fluid, valid)

    boundary_method = 'shifted-links-v1' if hasattr(session.solver, 'external_links') else 'halfway-specular-stress-v1' if session.spec.get('neutral_precursor') else session.spec.get('boundary_method', 'legacy-equilibrium-v1')
    physical_model_status = ('unvalidated-neutral-external' if session.spec['neutral_precursor'].get('mode') == 'external' else 'unvalidated-neutral-precursor') if session.spec.get('neutral_precursor') else 'not-assessed'
    boundary_diagnostics = (dict(session.solver.external_links.report) if hasattr(session.solver, 'external_links') else dict(session.solver.general_boundary.report) if hasattr(session.solver, 'general_boundary') else None)
    wall_diagnostics = dict(session.solver.rough_floor.report) if hasattr(session.solver, 'rough_floor') else None
    dissipation_storage = session.solver.collision.storage_resolution(flow, fluid) if valid and hasattr(session.solver.collision, 'storage_resolution') else None
    absolute_time_seconds = float(session.spec.get('time_origin_seconds', 0.0)) + float(flow.units.convert_time_to_pu(flow.i))
    return dict(policy=POLICY, status=worst, current_status=state, reasons=reasons, trigger=trigger, iteration=iteration, time_seconds=time_seconds, max_lattice_mach=maximum, **peaks, mach_exceedance_cells=count, max_density_deviation=deviation, boundary_method=boundary_method, boundary_diagnostics=boundary_diagnostics, collision_method=session.spec.get('collision', 'regularized'), finite=finite, positive_density=positive, boundary_flux=flux, backflow=backflow, physical_model_status=physical_model_status, wall_diagnostics=wall_diagnostics, dissipation_storage=dissipation_storage, cadence_steps=5, transfer_eligible=bool(worst == 'within-tested-envelope'), transfer_scope=('experimental-neutral-nesting' if session.spec.get('neutral_precursor') else 'numerical-envelope'), absolute_time_seconds=absolute_time_seconds, scope='Sampled low-Mach envelope only; not convergence, atmospheric validation or conservation certification')

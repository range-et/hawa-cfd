def _render_solver_dicts(bundle: Dict[str, Any]) -> Dict[str, str]:
    rho = bundle['density_kg_m3']
    mesh = bundle['mesh']
    solver = mesh.get('solver', 'simpleFoam')
    max_iters = int(mesh.get('max_iterations', 1000))
    delta_t = float(mesh.get('delta_t', 1.0))
    res_tol = float(mesh.get('residual_tolerance', 1e-9))
    ddt_scheme = 'steadyState' if solver == 'simpleFoam' else 'Euler'
    div_u = 'bounded Gauss linearUpwind grad(U)' if solver == 'simpleFoam' else 'Gauss linear'
    ctrl, schemes = _render_control_and_schemes(solver, max_iters, delta_t, ddt_scheme, div_u)
    p_ref_lines = ''
    if mesh.get('p_ref_cell') is not None:
        p_ref_val = float(mesh.get('p_ref_value', 0.0)) / float(rho)
        p_ref_lines = f"    pRefCell        {int(mesh['p_ref_cell'])};\n    pRefValue       {p_ref_val:.12g};\n"
    probe_lines = '\n'.join(f"    ({p['location_m'][0]:.12g} {p['location_m'][1]:.12g} {p['location_m'][2]:.12g})" for p in bundle['probes'])
    probes_dict = _FOAM_HEADER.format(cls='dictionary', obj='probes') + 'type            probes;\nlibs            (sampling);\nfields          (p U);\ninterpolationScheme cellPoint;\nprobeLocations\n(\n' + probe_lines + '\n);\n'
    return {
        'system/controlDict': ctrl,
        'system/fvSchemes': schemes,
        'system/fvSolution': _render_fv_solution(res_tol, p_ref_lines),
        'system/probes': probes_dict
    }

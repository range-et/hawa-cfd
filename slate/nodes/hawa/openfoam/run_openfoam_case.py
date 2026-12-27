def run_openfoam_case(case_dir: Any, bundle: Dict[str, Any], launcher: Any = None, runner: Any = None, timeout_s: float = 300) -> Dict[str, Any]:
    import re
    from pathlib import Path
    validate_bundle(bundle)
    info = detect_openfoam(launcher=launcher, runner=runner)
    if not info['available']:
        raise RuntimeError('OpenFOAM unavailable: ' + info.get('reason', 'missing required tools'))
    exe = info['launcher']
    exec_fn = runner or _default_runner
    cdir = Path(case_dir)
    if (cdir / 'postProcessing').exists() or (cdir / 'constant' / 'polyMesh').exists() or \
       any(p.is_dir() and re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?', p.name) and float(p.name) != 0.0 for p in cdir.iterdir()):
        raise ValueError('OpenFOAM case contains previous run output; publish a fresh case directory')
    try:
        (cdir / '.hawa-run-started').open('x').close()
    except FileExistsError:
        raise ValueError('OpenFOAM case was already run; publish a fresh case directory')
    solver = bundle['mesh'].get('solver', 'simpleFoam')
    logs = _execute_openfoam_steps(cdir, exe, solver, exec_fn, timeout_s)
    check_summary = parse_check_mesh(logs['checkMesh'], bundle['domain_origin_m'], bundle['domain_size_m'])
    t_u, t_p, probes_out, pairs = _collect_openfoam_probes(cdir, bundle)
    converged = ('SIMPLE solution converged' in logs[solver]) if solver == 'simpleFoam' else True
    return dict(solver=solver, openfoam_version=info['version'], openfoam_options=info['options'],
                converged=converged, sample_time=t_u, pressure_sample_time=t_p,
                check_mesh=check_summary, probes=probes_out, pressure_pairs=pairs)

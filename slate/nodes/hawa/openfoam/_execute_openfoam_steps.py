def _execute_openfoam_steps(cdir: Path, exe: str, solver: str, exec_fn: Any, timeout_s: float) -> Dict[str, str]:
    steps = [('blockMesh', 'blockMesh'), ('checkMesh', 'checkMesh'), (solver, solver), ('probes', 'postProcess -func probes -latestTime')]
    logs: Dict[str, str] = {}
    for label, cmd_str in steps:
        shell_cmd = f'cd {shlex.quote(str(cdir))} && {cmd_str}'
        rc, out, err = exec_fn([exe, '-c', shell_cmd], timeout_s)
        logs[label] = out + ('\n' + err if err else '')
        (cdir / f'{label}.log').write_text(logs[label], encoding='utf-8')
        if rc != 0:
            raise RuntimeError(f'OpenFOAM step {label} failed with exit code {rc}')
    return logs

def detect_openfoam(launcher: Any = None, runner: Any = None) -> Dict[str, Any]:
    import subprocess
    from typing import List, Tuple, Dict, Any

    exe = launcher or shutil.which('openfoam2606') or shutil.which('openfoam')
    if not exe:
        return {'available': False, 'launcher': None, 'reason': 'No openfoam2606 or openfoam launcher found on PATH'}

    exec_fn = runner or _default_runner
    probe_cmd = (
        'echo "VERSION=${WM_PROJECT_VERSION:-unknown}" && '
        'echo "OPTIONS=${WM_OPTIONS:-unknown}" && '
        + ' && '.join(f'echo "TOOL:{t}=$(command -v {t} || true)"' for t in _REQUIRED_TOOLS)
    )
    rc, out, err = exec_fn([exe, '-c', probe_cmd], 60)
    if rc != 0:
        return {'available': False, 'launcher': exe, 'reason': f'Launcher exited {rc}: {err.strip() or out.strip()}'}

    lines = out.strip().splitlines()
    version = options = None
    tools: Dict[str, str] = {}
    for line in lines:
        if line.startswith('VERSION='):
            version = line.split('=', 1)[1].strip()
        elif line.startswith('OPTIONS='):
            options = line.split('=', 1)[1].strip()
        elif line.startswith('TOOL:'):
            key_val = line[5:]
            if '=' in key_val:
                key, val = key_val.split('=', 1)
                tools[key.strip()] = val.strip()

    missing = [t for t in _REQUIRED_TOOLS if not tools.get(t)]
    if version != 'v2606':
        return {'available': False, 'launcher': exe, 'version': version, 'reason': 'Unsupported OpenFOAM version; this adapter requires v2606'}

    return {'available': bool(version and not missing), 'launcher': exe, 'version': version, 'options': options, 'tools': tools, 'missing_tools': missing}

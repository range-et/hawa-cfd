def diagnose_install_state(installed: Any, required: Any, expected_python_minor: str = '3.9') -> Dict[str, Any]:
    if not isinstance(installed, dict) or not isinstance(required, dict) or len(required) == 0:
        raise ValueError('installed and nonempty required dicts are required')
    
    python_version = str(installed.get('python', ''))
    python_ok = python_version.startswith(expected_python_minor + '.') or python_version == expected_python_minor
    
    missing = []
    mismatched = []
    
    for pkg in sorted(required.keys()):
        req_ver = str(required[pkg])
        inst_ver = installed.get(pkg)
        if not inst_ver:
            missing.append(pkg)
        else:
            inst_str = str(inst_ver)
            matches = (inst_str == req_ver) if '+' in req_ver else (inst_str.split('+', 1)[0] == req_ver)
            if not matches:
                mismatched.append(pkg)
    
    actions = []
    if not python_ok:
        actions.append(f'Reinstall Rhino embedded Python {expected_python_minor}')
    if missing:
        actions.append('Install missing packages: ' + ', '.join(missing))
    if mismatched:
        actions.append('Re-sync pinned versions: ' + ', '.join(mismatched))
    
    return {
        'healthy': bool(python_ok and not missing and not mismatched),
        'python_ok': python_ok,
        'missing': missing,
        'mismatched': mismatched,
        'actions': actions
    }

def parse_check_mesh(text: str, expected_origin: Any, expected_size: Any, tol: float = 1e-6) -> Dict[str, Any]:
    # Extract cell count
    cell_match = re.search(r'^\s*cells:\s+(\d+)\s*$', text, re.MULTILINE)
    if not cell_match:
        raise ValueError('checkMesh output missing cell count or bounding box')
    cells = int(cell_match.group(1))

    # Extract bounding box
    bbox_match = re.search(r'Overall domain bounding box\s+\(([^)]+)\)\s+\(([^)]+)\)', text)
    if not bbox_match:
        raise ValueError('checkMesh output missing cell count or bounding box')
    lo_str, hi_str = bbox_match.groups()
    lo = [float(v) for v in lo_str.split()]
    hi = [float(v) for v in hi_str.split()]

    if len(lo) != 3 or len(hi) != 3:
        raise ValueError('Malformed checkMesh bounding box')

    # Check Mesh OK
    if 'Mesh OK.' not in text:
        raise ValueError('checkMesh did not report Mesh OK')

    # Compute expected bounds
    exp_lo = [float(v) for v in expected_origin]
    exp_hi = [float(expected_origin[i] + expected_size[i]) for i in range(3)]

    # Validate against expected
    if not (np.allclose(lo, exp_lo, atol=tol, rtol=0.0) and np.allclose(hi, exp_hi, atol=tol, rtol=0.0)):
        raise ValueError(f'checkMesh bounding box {(lo, hi)} does not match contract {(exp_lo, exp_hi)}')

    return {'mesh_ok': True, 'cells': cells, 'min_m': lo, 'max_m': hi}

def parse_probes_vector(text: str, expected_count: int) -> Tuple[float, List[List[float]]]:
    lines = [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith('#')]
    if not lines:
        raise ValueError('OpenFOAM vector probe output contains no data rows')
    
    row = lines[-1]
    time_match = re.match(r'^(\S+)\s+(.*)$', row)
    if not time_match:
        raise ValueError('Malformed OpenFOAM vector probe row')
    
    try:
        time_val = float(time_match.group(1))
    except ValueError:
        raise ValueError('Malformed OpenFOAM vector probe row')
    
    if not math.isfinite(time_val):
        raise ValueError('Non-finite time in OpenFOAM vector probe output')
    
    vectors = re.findall(r'\(([^)]+)\)', time_match.group(2))
    if len(vectors) != expected_count:
        raise ValueError(f'Expected {expected_count} vector probe values, got {len(vectors)}')
    
    parsed = []
    for vec_str in vectors:
        parts = vec_str.split()
        if len(parts) != 3:
            raise ValueError('Malformed or non-finite vector in OpenFOAM probe output')
        try:
            coords = [float(p) for p in parts]
        except ValueError:
            raise ValueError('Malformed or non-finite vector in OpenFOAM probe output')
        if not all(math.isfinite(c) for c in coords):
            raise ValueError('Malformed or non-finite vector in OpenFOAM probe output')
        parsed.append(coords)
    
    return time_val, parsed

def parse_probes_scalar(text: str, expected_count: int) -> Tuple[float, List[float]]:
    rows = [line.strip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith('#')]
    if not rows:
        raise ValueError('OpenFOAM scalar probe output contains no data rows')
    
    tokens = rows[-1].split()
    if len(tokens) != expected_count + 1:
        raise ValueError(f'Expected {expected_count} scalar probe values, got {len(tokens) - 1}')
    
    time_val = float(tokens[0])
    values = [float(tok) for tok in tokens[1:]]
    
    if not math.isfinite(time_val) or not all(math.isfinite(v) for v in values):
        raise ValueError('Non-finite value in OpenFOAM scalar probe output')
    
    return time_val, values

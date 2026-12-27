def example_size(name: str, size: Optional[int] = None) -> int:
    if name not in CASES:
        raise ValueError('Unknown example')
    
    if size is None:
        n = 12 if CASES[name][0] == 'tgv3d' else 32
    else:
        n = size
    
    if type(n) is not int or not (8 <= n <= 128):
        raise ValueError('Example size must be an integer from 8 to 128')
    
    return n

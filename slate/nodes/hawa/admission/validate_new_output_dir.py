def validate_new_output_dir(directory: Any) -> Path:
    if not isinstance(directory, (str, Path)) or not str(directory).strip():
        raise ValueError('Choose an output folder path in a writable location before starting')
    
    target = Path(directory).expanduser().resolve()
    
    if target.exists():
        raise ValueError('Output folder already exists ({}); choose a new folder name'.format(target))
    
    ancestor = target.parent
    while not ancestor.exists() and ancestor != ancestor.parent:
        ancestor = ancestor.parent
    
    if not ancestor.is_dir() or not os.access(str(ancestor), os.W_OK | os.X_OK):
        raise ValueError('Output folder parent is not writable ({}); choose a writable folder before starting'.format(ancestor))
    
    return target

def validate_new_output_file(path: Any) -> Path:
    if not isinstance(path, (str, Path)) or not str(path).strip():
        raise ValueError('Choose an output file path in a writable folder before starting')
    
    target = Path(path).expanduser()
    
    if target.exists() or target.is_symlink():
        raise ValueError('Output file already exists ({}); choose a new file path or remove the existing file'.format(target))
    
    parent = target.resolve().parent
    
    if not parent.exists() or not parent.is_dir():
        raise ValueError('Output folder does not exist ({}); create it or choose an existing writable folder'.format(parent))
    
    if not os.access(str(parent), os.W_OK | os.X_OK):
        raise ValueError('Output folder is not writable ({}); choose a writable folder for the output file'.format(parent))
    
    return target

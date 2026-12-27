def load_mesh(path: Any) -> Dict[str, Any]:
    suffix = Path(path).suffix.lower()
    if suffix == '.stl':
        return load_stl(path)
    if suffix == '.obj':
        return load_obj(path)
    raise ValueError('Unsupported mesh format (expected .stl or .obj): ' + suffix)

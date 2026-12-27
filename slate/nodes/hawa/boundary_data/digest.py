def digest(path: Any) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(1024**2):
            h.update(chunk)
    return h.hexdigest()

def _save_frame_file(fields: Dict[str, Any], meta: Dict[str, Any], path_val: Any, checkpoint: Any) -> Dict[str, str]:
    checkpoint(0)
    metadata = np.array(json.dumps(meta))
    path = Path(path_val)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='wb', dir=path.parent, prefix='.hawa-frame.', suffix='.tmp', delete=False) as output:
            temporary = Path(output.name)
            np.savez_compressed(output, **fields, metadata=metadata)
            output.flush()
            os.fsync(output.fileno())
        checkpoint(0)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink(missing_ok=True)
    return {'path': str(path)}

def _dispatch_export(session: Any, request: Any) -> Dict[str, Any]:
    if request.get('format', 'npz') != 'npz':
        from hawa.exports import export_csv
        return export_csv(session, request)
    path = Path(request['path'])
    path.parent.mkdir(parents=True, exist_ok=True)
    with session.lock:
        arrays = session.fields()
        metadata = np.array(json.dumps({
            'case': session.spec,
            'quality': session.quality,
            'iteration': session.flow.i,
            'time': session.flow.units.convert_time_to_pu(session.flow.i)
        }))
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='wb', dir=path.parent, prefix='.hawa-export.', suffix='.tmp', delete=False) as out:
            temporary = Path(out.name)
            np.savez_compressed(out, **arrays, metadata=metadata)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return {'path': str(path)}

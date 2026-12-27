def write_openfoam_case(bundle: Dict[str, Any], destination: Any, overwrite: bool = False) -> Dict[str, Any]:
    validate_bundle(bundle)
    dest = Path(destination)
    if dest.exists() and not overwrite:
        raise FileExistsError('Destination already exists: ' + str(dest))
    dest.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix='.hawa-openfoam-', dir=str(dest.parent)))
    backup = None
    try:
        bundle_dir = staging / 'bundle'
        case_dir = staging / 'openfoam'
        bundle_dir.mkdir(parents=True)
        case_dir.mkdir(parents=True)
        files = _render_openfoam_files(bundle)
        hashes = {}
        case_bytes = (json.dumps(bundle, indent=2, sort_keys=True) + '\n').encode('utf-8')
        (bundle_dir / 'case.json').write_bytes(case_bytes)
        hashes['bundle/case.json'] = hashlib.sha256(case_bytes).hexdigest()
        for rel, content in sorted(files.items()):
            target = case_dir / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            data = content.encode('utf-8')
            target.write_bytes(data)
            hashes['openfoam/' + rel] = hashlib.sha256(data).hexdigest()
        manifest = {
            'schema': SCHEMA,
            'adapter_version': ADAPTER_VERSION,
            'case_id': bundle['case_id'],
            'files': hashes
        }
        (bundle_dir / 'manifest.json').write_bytes((json.dumps(manifest, indent=2, sort_keys=True) + '\n').encode('utf-8'))
        if dest.exists():
            backup = Path(tempfile.mkdtemp(prefix='.hawa-openfoam-backup-', dir=str(dest.parent)))
            backup.rmdir()
            os.replace(str(dest), str(backup))
        os.replace(str(staging), str(dest))
        if backup is not None:
            shutil.rmtree(backup)
        return {'root': str(dest), 'openfoam_dir': str(dest / 'openfoam'), 'manifest': manifest}
    except Exception:
        if backup is not None and not dest.exists():
            os.replace(str(backup), str(dest))
        shutil.rmtree(staging, ignore_errors=True)
        raise

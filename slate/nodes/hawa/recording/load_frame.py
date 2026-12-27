def load_frame(manifest: Any, index: Any) -> Dict[str, Any]:
    from hawa.fields import read_frame, store
    path, data, _ = read_manifest(manifest)
    if type(index) is not int or not (0 <= index < len(data['frames'])):
        raise ValueError('Frame index outside recording')
    entry = data['frames'][index]
    arrays, meta = read_frame(path.parent / entry['file'])
    if meta['case'] != data['case'] or meta.get('time') != entry['time']:
        raise ValueError('Recording frame metadata does not match the manifest')
    return store(arrays, meta)

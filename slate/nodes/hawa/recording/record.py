def record(session: Any, steps: Any, interval: Any, directory: Any, checkpoint: Any) -> Dict[str, Any]:
    if type(steps) is not int or not 1 <= steps <= 100000:
        raise ValueError('Recording steps must be 1..100000')
    if type(interval) is not int or interval < 1:
        raise ValueError('Frame interval must be positive')
    if steps < session.flow.i:
        raise ValueError('Recording target precedes the current simulation time')

    frame_count = 1 + steps // interval - session.flow.i // interval + int(steps % interval != 0 and steps > session.flow.i)
    if frame_count > 1000:
        raise ValueError('Recording exceeds 1000 frame budget')

    from hawa.admission import validate_new_output_dir
    case = {**session.spec, 'physical_dx': float(session.flow.units.convert_length_to_pu(1))}
    root = validate_new_output_dir(directory)
    root.mkdir(parents=True, exist_ok=False)

    frames = []
    saved_bytes = 0

    def save():
        nonlocal saved_bytes
        result = _save_frame(session, root, case, len(frames), saved_bytes, checkpoint)
        saved_bytes, entry = result[0], result[1]
        frames.append(entry)
        manifest = {'case': case, 'frames': frames, 'complete': session.flow.i == steps}
        temporary = root / 'manifest.tmp'
        temporary.write_text(json.dumps(manifest, indent=2))
        temporary.replace(root / 'manifest.json')

    save()
    while session.flow.i < steps:
        checkpoint(session.flow.i)
        n = min(5, steps - session.flow.i, interval - session.flow.i % interval)
        session.advance(n)
        if session.flow.i % interval == 0 or session.flow.i == steps:
            save()

    session.target = steps
    session.state = 'completed'
    return {'manifest': str(root / 'manifest.json'), 'frames': len(frames)}

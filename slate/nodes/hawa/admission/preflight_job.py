def preflight_job(request: Dict[str, Any]) -> None:
    if request.get('kind') == 'record':
        validate_new_output_dir(request.get('directory'))
    elif request.get('kind') == 'query':
        inner = request.get('request', {})
        if inner.get('op') == 'boundary' and inner.get('action') == 'capture':
            validate_new_output_file(inner.get('path'))
            spec = inner.get('case')
            if isinstance(spec, dict):
                reserve = 512 if spec.get('neutral_precursor', {}).get('mode') == 'external' else 64
                check_capture_budget(spec, reserve)

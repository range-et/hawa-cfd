def export_csv(session: Any, request: Dict[str, Any], checkpoint: Any = None) -> Dict[str, Any]:
    import csv
    import json
    import os
    from pathlib import Path
    import tempfile

    request = validate_request(request)
    path = Path(request['path'])
    destination = str(path.resolve()).casefold()

    with DESTINATION_LOCK:
        if destination in DESTINATIONS:
            raise ValueError('CSV destination is already being exported; wait or choose another path')
        DESTINATIONS.add(destination)

    temporary = None
    try:
        if checkpoint is not None:
            checkpoint(0)
        data, meta = capture(session, request)
        table = request['table']
        rows = (
            field_rows(data, meta) if table == 'fields' else
            probe_rows(data, meta, request['points']) if table == 'probes' else
            load_rows(data, meta)
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode='w', encoding='utf-8', newline='', dir=path.parent,
            prefix='.hawa-export.', suffix='.tmp', delete=False
        ) as out:
            temporary = Path(out.name)
            writer = csv.writer(out)
            writer.writerow([meta['schema'], json.dumps(meta, allow_nan=False)])
            writer.writerow(meta['columns'])
            written = 0
            for number, row in enumerate(rows):
                if checkpoint is not None and number % 1024 == 0:
                    checkpoint(number)
                writer.writerow(row)
                written += 1
            if written != meta['rows']:
                raise ValueError('CSV row count changed during export')
            out.flush()
            os.fsync(out.fileno())
        if checkpoint is not None:
            checkpoint(meta['rows'])
        os.replace(temporary, path)
        keys = ('table', 'rows', 'artifact_id', 'session', 'case_hash', 'iteration', 'local_time', 'time_origin', 'absolute_time', 'source_state', 'attribution')
        return {'path': str(path), 'format': 'csv', **{key: meta[key] for key in keys}}
    finally:
        try:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        finally:
            with DESTINATION_LOCK:
                DESTINATIONS.discard(destination)

def retain_frame(detail: Any, entry: Any) -> Any:
    fields = detail.pop('last_field', None)
    if fields is None:
        return None
    import hawa.fields as _fields
    stamp = fields.pop('snapshot')
    meta = dict(
        iteration=stamp['steps'],
        time=stamp['physical_time'],
        case=dict(
            entry['spec'],
            physical_dx=entry['spec']['dx'],
            reference_pressure=entry['request']['references']['pressure_pa']
        ),
        mean=False,
        samples=0,
        quality=detail['quality'],
        phase=detail['phase'],
        identity=detail['identity'],
        session=detail['session'],
        snapshot=stamp
    )
    return _fields.store(fields, meta)

def validate_provenance(quality: Dict[str, Any], iteration: int) -> None:
    for quantity in ('lattice_mach', 'density_deviation'):
        key = 'peak_sampled_' + quantity
        peak = quality.get(key, 0)
        step = quality.get(key + '_iteration')
        if type(peak) not in (int, float) or not math.isfinite(peak) or peak < 0:
            raise ValueError('Checkpoint quality provenance is invalid')
        if step is not None and (type(step) is not int or not 0 <= step <= iteration):
            raise ValueError('Checkpoint quality provenance is invalid')

    trigger = quality.get('trigger')
    if trigger is None:
        return

    if not isinstance(trigger, dict):
        raise ValueError('Checkpoint quality trigger is invalid')

    status = quality.get('status')
    t_status = trigger.get('status')
    if t_status not in ('warning', 'rejected') or t_status != status:
        raise ValueError('Checkpoint quality trigger is invalid')

    t_step = trigger.get('iteration')
    if type(t_step) is not int or not 0 <= t_step <= iteration:
        raise ValueError('Checkpoint quality trigger is invalid')

    t_time = trigger.get('time_seconds')
    if type(t_time) not in (int, float) or not math.isfinite(t_time) or t_time < 0:
        raise ValueError('Checkpoint quality trigger is invalid')

    violations = trigger.get('violations')
    if not isinstance(violations, list) or not violations:
        raise ValueError('Checkpoint quality trigger is invalid')

    limits = {
        'max_lattice_mach': 0.15 if status == 'rejected' else 0.1,
        'max_density_deviation': 0.1 if status == 'rejected' else 0.05
    }

    for v in violations:
        if not isinstance(v, dict):
            raise ValueError('Checkpoint quality violation is invalid')
        quantity = v.get('quantity')
        value = v.get('value')
        limit = v.get('limit')

        if quantity == 'finite_positive_fluid':
            ok = status == 'rejected' and value is False and limit is True
        else:
            ok = (isinstance(quantity, str) and 
                  quantity in limits and
                  type(value) in (int, float) and 
                  math.isfinite(value) and
                  type(limit) in (int, float) and 
                  limit == limits[quantity] and 
                  value > limit)
        if not ok:
            raise ValueError('Checkpoint quality violation is invalid')

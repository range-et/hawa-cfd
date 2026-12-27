def _validate_study_params(request: Any) -> None:
    points = request['operating_points']
    if not (isinstance(points, list) and 1 <= len(points) <= 64):
        raise ValueError('Provide 1..64 ordered angle/speed points')
    for point in points:
        if not (isinstance(point, dict) and set(point) == {'angle_deg', 'speed_m_s'}):
            raise ValueError('Operating point requires angle_deg and speed_m_s')
        _number(point['angle_deg'], 'angle_deg')
        _number(point['speed_m_s'], 'speed_m_s', True)

    refs = request['references']
    if not (isinstance(refs, dict) and set(refs) == {'area_m2', 'chord_m', 'pressure_pa'}):
        raise ValueError('References require area_m2, chord_m and pressure_pa')
    for key in refs:
        _number(refs[key], key, key != 'pressure_pa')

    pivot = request['pivot_world_m']
    if not (isinstance(pivot, list) and len(pivot) == 3):
        raise ValueError('Pivot requires three world metre coordinates')
    for value in pivot:
        _number(value, 'pivot_world_m')

    settling, samples = request['settling_steps'], request['sample_steps']
    if (type(settling) is not int or settling < 0 or
        type(samples) is not int or samples < 4 or
        settling + samples > 100000):
        raise ValueError('Require nonnegative settling, >=4 samples and <=100000 steps')

    tolerance = _number(request['stationarity_tolerance'], 'stationarity_tolerance')
    if tolerance < 0:
        raise ValueError('Stationarity tolerance must be nonnegative')

    case_id = request['case_id']
    if not (isinstance(case_id, str) and case_id.strip()):
        raise ValueError('Case identity must be nonempty')

    generation = request['generation']
    if not (type(generation) is int and generation >= 0):
        raise ValueError('Generation must be a nonnegative integer')

    probes = request['probes']
    if not (isinstance(probes, list) and len(probes) <= 256):
        raise ValueError('Provide at most 256 fluid probes')
    probe_ids = set()
    for probe in probes:
        model = Probe.model_validate(probe)
        if model.body_id is not None:
            raise ValueError('Stationary studies currently accept world-fixed fluid probes only')
        probe_ids.add(probe['probe_id'])
    if len(probe_ids) != len(probes):
        raise ValueError('Probe IDs must be unique')

    count = len(points)
    geometry = request['geometry']
    case = request['case']
    if (count * math.prod(case['shape']) > 1500000 or
        count * (settling + samples) * (1 + len(probes)) > 100000 or
        count * len(geometry['vertices_m']) > 200000 or
        count * len(geometry['triangles']) > 400000):
        raise ValueError('Stationary study exceeds aggregate retained-row/grid/mesh budget')

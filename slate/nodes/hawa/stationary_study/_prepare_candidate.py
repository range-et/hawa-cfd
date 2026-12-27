def _prepare_candidate(index: int, point: Any, request: Any, domain: Any, pivot: Any, vertices: Any, checkpoint: Any) -> Any:
    import math
    import numpy as np
    from copy import deepcopy

    a = math.radians(point['angle_deg']); c, s = math.cos(a), math.sin(a)
    rotation = np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])
    geometry = dict(vertices_m=((vertices - pivot) @ rotation.T + pivot).tolist(),
                    triangles=deepcopy(request['geometry']['triangles']))
    solid = voxelize_mesh(geometry, domain, checkpoint)
    spec = deepcopy(request['case']); spec.update(solid=solid, speed=float(point['speed_m_s']), collision='bgk')
    candidate = dict(candidate_id='study-{:03d}'.format(index), angle_deg=float(point['angle_deg']),
                     speed_m_s=float(point['speed_m_s']), geometry_hash=_geometry_hash(geometry),
                     case_hash=case_key(spec))
    identity = dict(case_id=request['case_id'], candidate_id=candidate['candidate_id'], revision=0,
                    generation=request['generation'], case_hash=candidate['case_hash'],
                    geometry_hash=candidate['geometry_hash'])
    refs = dict(request['references'], density_kg_m3=spec['density'], speed_m_s=spec['speed'],
                drag_axis_world=[1.0, 0.0, 0.0], lift_axis_world=[0.0, 0.0, 1.0])
    dt = spec.get('mach', 0.05) * spec['dx'] / (math.sqrt(3) * spec['speed'])
    measurement = dict(schema='hawa-measurement-1', identity=identity, references=refs,
                       bodies=[dict(body_id='body', moment_origin_world_m=request['pivot_world_m'])],
                       window=dict(start_s=request['settling_steps'] * dt,
                                   end_s=(request['settling_steps'] + request['sample_steps'] - 1) * dt,
                                   minimum_samples=request['sample_steps'],
                                   stationarity_absolute_coefficient_tolerance=request['stationarity_tolerance']))
    validate_request(measurement)
    return (candidate['candidate_id'],
            dict(candidate=candidate, spec=spec, body_indices={'body': solid}, request=measurement,
                 probes=deepcopy(request['probes']), origin_world_m=domain['origin_world_m'],
                 basis=np.eye(3).tolist(), steps=request['settling_steps'] + request['sample_steps'],
                 selected_body_id='body', dtype='float32', geometry=geometry))

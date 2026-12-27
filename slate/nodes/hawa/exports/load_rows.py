def load_rows(history: List[Dict[str, Any]], meta: Dict[str, Any]) -> Any:
    import hawa.motion as _motion
    import json
    import math
    import numpy as np

    bodies = meta['case']['moving_bodies']
    ids = [body['id'] for body in bodies]
    if any(not isinstance(ident, str) or not ident for ident in ids) or len(set(ids)) != len(ids):
        raise ValueError('Load history requires unique nonempty body IDs')
    
    previous = 0.0
    for number, record in enumerate(history):
        time = record['time']
        if type(time) not in (int, float) or not math.isfinite(time) or time <= previous or time > meta['local_time'] + meta['history']['dt'] * 1e-9:
            raise ValueError('Load history times must increase and not exceed capture time')
        previous = time
        
        loads = record['loads']
        if not isinstance(loads, list) or len(loads) != len(ids) or any(
            not isinstance(load, dict) or not {'id', 'force', 'torque', 'power'}.issubset(load) for load in loads
        ) or [load['id'] for load in loads] != ids:
            raise ValueError('Load history body IDs must match case order without gaps')
        
        for body, load in zip(bodies, loads):
            force, torque, power = load['force'], load['torque'], load['power']
            if not isinstance(force, list) or len(force) != 3 or not isinstance(torque, list) or len(torque) != 3 or any(
                type(v) not in (int, float) or not math.isfinite(v) for v in force + torque + [power]
            ):
                raise ValueError('Load history requires finite force, torque and power')
            
            pivot = np.asarray(_motion.pose(body, time)['pivot'])
            if not np.isfinite(pivot).all():
                raise ValueError('Historical pivot must be finite')
            
            world = np.asarray(meta['origin']) + pivot @ np.asarray(meta['basis'])
            if not np.isfinite(world).all():
                raise ValueError('Export positions must be finite')
            
            yield [number, json.dumps(body['id'], ensure_ascii=False), time, meta['time_origin'] + time] + world.tolist() + [1] + force + torque + [power]

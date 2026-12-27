def pose(body: Dict[str, Any], time: float) -> Dict[str, Any]:
    import math
    import numpy as np

    m = body.get('motion', {})
    kind = m.get('type', 'fixed')
    axis = np.asarray(m.get('axis', [1.0, 0.0, 0.0]), float)
    axis /= np.linalg.norm(axis)
    ramp = float(m.get('ramp', 0.0))
    t = max(0.0, float(time))

    if ramp > 0.0 and t < ramp:
        r = 0.5 * (1.0 - math.cos(math.pi * t / ramp))
        dr = 0.5 * math.pi / ramp * math.sin(math.pi * t / ramp)
        integral = 0.5 * (t - ramp / math.pi * math.sin(math.pi * t / ramp))
    else:
        r = 1.0
        dr = 0.0
        integral = t - ramp / 2.0

    displacement = np.zeros(3)
    velocity = np.zeros(3)
    angle = 0.0
    omega = 0.0

    if kind == 'translation':
        speed = float(m.get('speed', 0.0))
        displacement = axis * speed * integral
        velocity = axis * speed * r
    elif kind == 'rotation':
        omega0 = float(m.get('rpm', 0.0)) * 2.0 * math.pi / 60.0
        angle = omega0 * integral
        omega = omega0 * r
    elif kind == 'oscillation':
        w = 2.0 * math.pi * float(m.get('frequency', 0.0))
        phase = float(m.get('phase', 0.0))
        a = float(m.get('amplitude', 0.0))
        x = a * (math.sin(w * t + phase) - math.sin(phase))
        v = a * w * math.cos(w * t + phase)
        if m.get('mode', 'translation') == 'rotation':
            angle = r * x
            omega = dr * x + r * v
        else:
            displacement = axis * r * x
            velocity = axis * (dr * x + r * v)

    rotation = _rodrigues(axis, angle)
    return {
        'id': body['id'],
        'time': t,
        'pivot': (np.asarray(body['pivot']) + displacement).tolist(),
        'rotation': rotation.tolist(),
        'velocity': velocity.tolist(),
        'omega': (axis * omega).tolist()
    }

def speed_bound(body: Dict[str, Any]) -> float:
    m = body.get('motion', {})
    kind = m.get('type', 'fixed')
    radius = body_radius(body)
    
    if kind == 'translation':
        return abs(float(m.get('speed', 0.0)))
    elif kind == 'rotation':
        return abs(float(m.get('rpm', 0.0))) * 2.0 * math.pi / 60.0 * radius
    elif kind == 'oscillation':
        freq = float(m.get('frequency', 0.0))
        amp = float(m.get('amplitude', 0.0))
        ramp = m.get('ramp', 0.0)
        ramp_term = (math.pi / float(ramp)) if ramp > 0.0 else 0.0
        v = abs(amp) * (2.0 * math.pi * freq + ramp_term)
        mode = m.get('mode', 'translation')
        return v * (radius if mode == 'rotation' else 1.0)
    else:
        return 0.0

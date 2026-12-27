def validate(spec: Dict[str, Any]) -> Dict[str, Any]:
    from hawa import roughness as _roughness
    c = spec.get('neutral_precursor')
    if not isinstance(c, dict) or c.get('schema') != 1 or c.get('experimental') is not True:
        raise ValueError('Neutral precursor requires schema 1 and explicit experimental=true')
    if spec.get('collision') != MODEL:
        raise ValueError('Neutral precursor requires ' + MODEL)
    mode = c.get('mode', 'precursor')
    if mode not in ('precursor', 'external'):
        raise ValueError('Unknown neutral mode')
    external = mode == 'external'
    forbidden = ('wall_links', 'moving_bodies', 'refinement_lower') if external else ('solid', 'solid_halo', 'wall_links', 'moving_bodies', 'boundary_field', 'boundary_set', 'refinement_lower')
    for key in forbidden:
        if spec.get(key):
            raise ValueError('Neutral precursor does not support ' + key)
    if external and spec.get('boundary_field') and spec['boundary_field'].get('schema') != 'hawa-boundary-series-2':
        raise ValueError('Neutral external flow requires BoundarySeries v2; recapture the parent for this child')
    allowed = {'schema', 'experimental', 'reference_height_m', 'roughness_length_m', 'direction', 'smagorinsky_constant', 'perturbation_fraction', 'wall_sample_index', 'wall_filter_seconds', 'mode'}
    unknown = set(c) - allowed
    if unknown:
        raise ValueError('Unknown neutral parameters: ' + ', '.join(sorted(unknown)))
    if not external and spec.get('boundaries') != ['periodic'] * 4 + ['wall', 'slip']:
        raise ValueError('Neutral precursor requires periodic X/Y, rough Z- and slip Z+ topology')
    z0 = _positive(c.get('roughness_length_m'), 'roughness length')
    href = _positive(c.get('reference_height_m'), 'reference height')
    dx = spec['dx']
    height = spec['shape'][2] * dx
    if not (z0 < dx / 2 and z0 < href < height):
        raise ValueError('Require z0 < dx/2 and z0 < reference height < channel height')
    _roughness.grid(spec)
    direction = np.asarray(c.get('direction', [1.0, 0.0, 0.0]), dtype=float)
    if direction.shape != (3,) or not np.isfinite(direction).all() or abs(direction[2]) > 1e-12 or not np.isclose(np.linalg.norm(direction), 1.0, rtol=0, atol=1e-10):
        raise ValueError('Neutral direction must be a horizontal unit vector')
    cs = float(c.get('smagorinsky_constant', 0.17))
    if not (0 <= cs <= 0.3):
        raise ValueError('Require 0 <= Cs <= 0.3 and perturbation fraction <= 0.1')
    amplitude = float(c.get('perturbation_fraction', 0.02))
    if not (0 <= amplitude <= 0.1):
        raise ValueError('Require 0 <= Cs <= 0.3 and perturbation fraction <= 0.1')
    sample = c.get('wall_sample_index', 0)
    if type(sample) is not int or not (0 <= sample < spec['shape'][2] - 1):
        raise ValueError('Wall sample index must be an interior Z lattice index')
    filter_seconds = c.get('wall_filter_seconds', 0.0)
    if not (isinstance(filter_seconds, (int, float)) and filter_seconds >= 0 and np.isfinite(filter_seconds)):
        raise ValueError('Wall filter seconds must be finite and nonnegative')
    top_speed = np.linalg.norm(neutral_profile(height, direction * spec['speed'], href, z0))
    if spec.get('mach', 0.05) * top_speed / spec['speed'] * (1 + amplitude * (2 + spec['shape'][1] / spec['shape'][0])) > 0.1:
        raise ValueError('Neutral initial profile exceeds conservative lattice Mach 0.10 budget')
    return {
        'method': MODEL,
        'storage': 'g=f-w',
        'experimental': True,
        'wall_location': 'half cell below/above first/last Z lattice plane',
        'height_m': height,
        'atmospheric_validation': False,
        'limits': ('external flow; stationary halo-classified bodies, planar rough floor, velocity/open faces; BoundarySeries v2 supported; no curved links or refinement' if external else 'periodic horizontal precursor; planar rough floor and free-slip lid; no buildings or open boundaries')
    }

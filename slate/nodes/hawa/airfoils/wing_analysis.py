def wing_analysis(span: float, root_chord: float, tip_chord: float, alpha: float, twist: float = 0.0, alpha_zero: float = 0.0, stations: int = 21, polar: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if not all(np.isfinite(x) for x in [span, root_chord, tip_chord, alpha, twist, alpha_zero]):
        raise ValueError('Finite conditions and positive dimensions required')
    if min(span, root_chord, tip_chord) <= 0.0:
        raise ValueError('Finite conditions and positive dimensions required')
    if type(stations) is not int or not (5 <= stations <= 101):
        raise ValueError('Stations must be 5..101')
    
    theta = np.arange(1, stations + 1) * np.pi / (stations + 1)
    y = -0.5 * span * np.cos(theta)
    eta = np.abs(2 * y / span)
    chord = root_chord + (tip_chord - root_chord) * eta
    modes = np.arange(1, stations + 1)
    matrix = np.sin(theta[:, None] * modes) * (2 * span / (np.pi * chord[:, None]) + modes / np.sin(theta[:, None]))
    rhs = np.deg2rad(alpha + twist * eta - alpha_zero)
    coeff = np.linalg.solve(matrix, rhs)
    
    area = span * (root_chord + tip_chord) / 2.0
    ar = span * span / area
    cl = float(np.pi * ar * coeff[0])
    cdi = float(np.pi * ar * np.sum(modes * coeff ** 2))
    circulation = 2 * span * (np.sin(theta[:, None] * modes) @ coeff)
    section_cl = (2.0 * circulation / chord).tolist()
    
    limits = 'Linear attached flow, unswept wing, section slope 2*pi/radian. CDi excludes profile drag. No stall prediction.'
    result = {
        'CL': cl, 'CDi': cdi, 'area': area, 'aspect_ratio': ar,
        'span_positions': y.tolist(), 'section_cl': section_cl, 'chords': chord.tolist(),
        'limits': limits
    }
    
    if polar is not None:
        eff = np.rad2deg(np.asarray(result['section_cl']) / (2 * np.pi)) + alpha_zero
        positions = np.r_[-span / 2, y, span / 2]
        chords_full = np.r_[tip_chord, chord, tip_chord]
        pts = [operating_point(polar, float(a)) for a in np.r_[alpha_zero, eff, alpha_zero]]
        cd_prof = float(np.trapezoid(np.array([pt['cd'] for pt in pts]) * chords_full, positions) / area)
        result['CD_profile'] = cd_prof
        result['CD_total'] = cdi + cd_prof
        result['polar_source'] = polar.get('source', 'provided')
        result['effective_alpha'] = eff.tolist()
        result['limits'] += ' Profile drag integrates the supplied polar; constant section conditions. Match local Reynolds/Mach and attached-flow range.'
    
    return result

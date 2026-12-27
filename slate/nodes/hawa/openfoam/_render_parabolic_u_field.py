def _render_parabolic_u_field(origin: Any, size: Any, cells: Any, face: str, velocity: Any, profile_axis: int) -> str:
    centers = _blockmesh_patch_face_centers(origin, size, cells, face)
    ax = int(profile_axis)
    lo = origin[ax]
    span = size[ax]
    
    lines = [
        '        type            fixedValue;',
        '        value           nonuniform List<vector>',
        f'        {len(centers)}',
        '        ('
    ]
    
    for pt in centers:
        eta = (pt[ax] - lo) / span
        w = 4.0 * eta * (1.0 - eta)
        lines.append(
            f'            ({velocity[0] * w:.12g} {velocity[1] * w:.12g} {velocity[2] * w:.12g})'
        )
    
    lines.append('        );')
    return '\n'.join(lines)

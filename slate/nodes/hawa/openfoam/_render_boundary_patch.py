def _render_boundary_patch(face: str, name: str, verts: str, cond: Dict[str, Any], dims: int, origin: Any, size: Any, cells: Any, rho: float) -> Tuple[str, str, str]:
    CYCLIC = {'x-':'xMax','x+':'xMin','y-':'yMax','y+':'yMin','z-':'zMax','z+':'zMin'}
    ptype = _foam_patch_type(face, cond, dims)
    
    if ptype == 'cyclic':
        bm = f'    {name}\n    {{\n        type cyclic;\n        neighbourPatch {CYCLIC[face]};\n        faces ({verts});\n    }}'
    else:
        bm = f'    {name}\n    {{\n        type {ptype};\n        faces ({verts});\n    }}'
    
    ctype = cond.get('type', 'patch')
    if ptype in ('cyclic', 'empty'):
        u_entry = p_entry = f'    {name}\n    {{\n        type            {ptype};\n    }}'
    elif ctype == 'wall':
        v = cond.get('velocity', [0.0, 0.0, 0.0])
        if all(abs(c) <= 1e-15 for c in v):
            u_entry = f'    {name}\n    {{\n        type            noSlip;\n    }}'
        else:
            u_entry = f'    {name}\n    {{\n        type            fixedValue;\n        value           uniform ({v[0]:.12g} {v[1]:.12g} {v[2]:.12g});\n    }}'
        p_entry = f'    {name}\n    {{\n        type            zeroGradient;\n    }}'
    elif ctype == 'velocity':
        v = cond.get('velocity', [0.0, 0.0, 0.0])
        if cond.get('profile') == 'parabolic':
            body = _render_parabolic_u_field(origin, size, cells, face, v, cond['profile_axis'])
            u_entry = f'    {name}\n    {{\n{body}\n    }}'
        else:
            u_entry = f'    {name}\n    {{\n        type            fixedValue;\n        value           uniform ({v[0]:.12g} {v[1]:.12g} {v[2]:.12g});\n    }}'
        p_entry = f'    {name}\n    {{\n        type            zeroGradient;\n    }}'
    elif ctype == 'pressure':
        p_kin = float(cond.get('pressure_pa', 0.0)) / float(rho)
        u_entry = f'    {name}\n    {{\n        type            zeroGradient;\n    }}'
        p_entry = f'    {name}\n    {{\n        type            fixedValue;\n        value           uniform {p_kin:.12g};\n    }}'
    else:  # slip
        u_entry = f'    {name}\n    {{\n        type            slip;\n    }}'
        p_entry = f'    {name}\n    {{\n        type            zeroGradient;\n    }}'
    
    return bm, u_entry, p_entry

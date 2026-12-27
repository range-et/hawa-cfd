def _render_mesh_and_fields(bundle: Dict[str, Any], bm_bounds: List[str], u_bounds: List[str], p_bounds: List[str]) -> Dict[str, str]:
    origin = bundle['domain_origin_m']
    size = bundle['domain_size_m']
    cells = bundle['mesh']['cells']
    rho = bundle['density_kg_m3']
    nu = bundle['kinematic_viscosity_m2_s']
    init_u = bundle['initial_velocity_m_s']
    init_p_kin = float(bundle.get('pressure_reference_pa', 0.0)) / float(rho)

    out = {}
    out['system/blockMeshDict'] = _render_blockmesh(origin, size, cells, bm_bounds)
    out['constant/transportProperties'] = _FOAM_HEADER.format(cls='dictionary', obj='transportProperties') + f'transportModel  Newtonian;\nnu              {nu:.12g};\n'
    out['constant/turbulenceProperties'] = _FOAM_HEADER.format(cls='dictionary', obj='turbulenceProperties') + 'simulationType  laminar;\n'
    out['0/U'] = _FOAM_HEADER.format(cls='volVectorField', obj='U') + f'dimensions      [0 1 -1 0 0 0 0];\ninternalField   uniform ({init_u[0]:.12g} {init_u[1]:.12g} {init_u[2]:.12g});\n' + 'boundaryField\n{\n' + '\n'.join(u_bounds) + '\n}\n'
    out['0/p'] = _FOAM_HEADER.format(cls='volScalarField', obj='p') + f'dimensions      [0 2 -2 0 0 0 0];\ninternalField   uniform {init_p_kin:.12g};\n' + 'boundaryField\n{\n' + '\n'.join(p_bounds) + '\n}\n'
    return out

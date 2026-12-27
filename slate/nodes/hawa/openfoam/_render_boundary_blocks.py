def _render_boundary_blocks(bundle: Dict[str, Any]) -> Tuple[List[str], List[str], List[str]]:
    dims = bundle['dimensions']
    origin = bundle['domain_origin_m']
    size = bundle['domain_size_m']
    cells = bundle['mesh']['cells']
    rho = bundle['density_kg_m3']
    
    by_face = {p['face']: p['condition'] for p in bundle['boundaries']}
    bm_bounds, u_bounds, p_bounds = [], [], []
    
    for face in FACES:
        name, _, _, verts = _FACE_META[face]
        bm, u, p = _render_boundary_patch(face, name, verts, by_face[face], dims, origin, size, cells, rho)
        bm_bounds.append(bm)
        u_bounds.append(u)
        p_bounds.append(p)
    
    return bm_bounds, u_bounds, p_bounds

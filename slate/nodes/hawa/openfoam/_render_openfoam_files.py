def _render_openfoam_files(bundle: Dict[str, Any]) -> Dict[str, str]:
    bm, ub, pb = _render_boundary_blocks(bundle)
    return {**_render_mesh_and_fields(bundle, bm, ub, pb), **_render_solver_dicts(bundle)}

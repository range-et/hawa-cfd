def _render_blockmesh(origin: Any, size: Any, cells: Any, bm_bounds: List[str]) -> str:
    x0, y0, z0 = origin
    lx, ly, lz = size
    nx, ny, nz = cells
    x1, y1, z1 = x0 + lx, y0 + ly, z0 + lz
    vertices = [
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
        (x0, y0, z1),
        (x1, y0, z1),
        (x1, y1, z1),
        (x0, y1, z1),
    ]
    vert_str = '\n'.join(f'    ({v[0]:.12g} {v[1]:.12g} {v[2]:.12g})' for v in vertices)
    header = _FOAM_HEADER.format(cls='dictionary', obj='blockMeshDict')
    return (
        f"{header}scale 1;\nvertices\n(\n{vert_str}\n);\nblocks\n(\n"
        f"    hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1)\n"
        f");\nedges ();\nboundary\n(\n" + '\n'.join(bm_bounds) + "\n);\n"
    )

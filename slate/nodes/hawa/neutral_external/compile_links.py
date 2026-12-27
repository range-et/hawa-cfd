def compile_links(spec: Dict[str, Any]) -> Dict[str, Any]:
    from typing import Dict, Any
    import numpy as np
    import lettuce as lt

    cs, n, shape, solid, halo = _validate_external_spec(spec)
    e = np.asarray(lt.D3Q19().e, dtype=int)
    coords = np.indices(shape).reshape(3, -1).T
    fluid = ~solid.ravel()
    links = []
    wall_masks = [np.zeros((19, n[0], n[1]), bool) for _ in range(2)]

    for q, d in enumerate(e):
        src = coords - d
        outside = (src < 0) | (src >= n)
        owner = np.full(len(coords), -1, dtype=np.int8)

        for kind in ('open', 'velocity'):
            for face, c in enumerate(cs):
                if c['type'] == kind:
                    a = face // 2
                    mask = (src[:, a] < 0) if face % 2 == 0 else (src[:, a] >= n[a])
                    owner[mask] = face

        for a in range(2):
            if cs[2 * a]['type'] == 'periodic':
                src[:, a] %= n[a]

        neighbour = halo[tuple((src + 1).T)]
        body = np.flatnonzero(fluid & neighbour)
        exterior = np.flatnonzero(fluid & ~neighbour & (owner >= 0))
        links.append(dict(body=body, external=exterior, owner=owner[exterior]))

        for side, z in enumerate((0, n[2] - 1)):
            wall = fluid & ~neighbour & (owner < 0) & outside[:, 2] & (coords[:, 2] == z)
            wall_masks[side][q] = wall.reshape(shape)[:, :, z]

    return dict(
        links=links,
        wall_masks=wall_masks,
        conditions=cs,
        report=dict(
            method=METHOD,
            body_links=sum(len(x['body']) for x in links),
            external_links=sum(len(x['external']) for x in links),
            ownership='one writer per incoming link; halo solids before exterior, then ground/lid',
            nonreflecting=False
        )
    )

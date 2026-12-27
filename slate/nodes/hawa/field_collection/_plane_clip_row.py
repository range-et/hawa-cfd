def _plane_clip_row(inside: List[Any], origin: np.ndarray, basis: np.ndarray, dx: float, row: Dict[str, Any]) -> List[Tuple[Any, str]]:
    pieces = [(inside, 'fluid')]
    if len(row['blocked']) and not row['meta']['case'].get('wall_links'):
        world = origin + np.asarray(inside) @ basis * dx
        local = (world - row['origin']) @ row['basis'].T / row['dx']
        if row.get('flat'):
            local[:, 2] = 0.0
        near = np.all(np.hstack((row['blocked'] + 0.5 >= local.min(0) - 1e-10, row['blocked'] - 0.5 <= local.max(0) + 1e-10)), axis=1)
        for cell in row['blocked'][near]:
            box = dict(row, origin=row['origin'] + (cell - 0.5) @ row['basis'] * row['dx'], shape=np.array([2, 2, 2]))
            kind = 'solid' if row['display'][tuple(cell)] else 'invalid'
            cut = []
            for fragment, old in pieces:
                if old != 'fluid':
                    cut.append((fragment, old))
                    continue
                ic, oc = _plane_partition(fragment, origin, basis, dx, box)
                cut.extend((part, 'fluid') for part in oc)
                if len(ic) >= 3:
                    cut.append((ic, kind))
            pieces = cut
    return pieces

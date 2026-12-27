def close_seams(vertices: Any, faces: Any, checkpoint: Any = None) -> Tuple[Any, Any]:
    if checkpoint is None:
        checkpoint = lambda _n: None
    if not faces:
        return vertices, faces
    keys, ids = np.unique(np.round(np.asarray(vertices, float), 9), axis=0, return_inverse=True)
    ids = ids.ravel()
    welded = ids[np.asarray(faces)]
    inserts = _close_seams_inserts(keys, welded, checkpoint)
    if not inserts:
        return vertices, faces
    first = np.full(len(keys), -1)
    first[ids[::-1]] = np.arange(len(ids))[::-1]
    out_verts = list(vertices)
    out = []
    for n, (face, w) in enumerate(zip(faces, welded)):
        if n % 64 == 0:
            checkpoint(n)
        split = []
        for k in range(3):
            a, b = int(w[k]), int(w[(k + 1) % 3])
            if a < b:
                split.append(inserts.get((a, b), []))
            else:
                split.append(inserts.get((b, a), [])[::-1])
        if not any(split):
            out.append(face)
            continue
        ring = [v for k in range(3) for v in [face[k]] + [int(first[m]) for m in split[k]]]
        if sum(map(bool, split)) == 1:
            k = next(i for i, s in enumerate(split) if s)
            apex = face[(k + 2) % 3]
            side = [face[k]] + [int(first[m]) for m in split[k]] + [face[(k + 1) % 3]]
            out.extend([side[j], side[j + 1], apex] for j in range(len(side) - 1))
        else:
            centre = len(out_verts)
            out_verts.append(np.mean([out_verts[v] for v in face], axis=0).tolist())
            out.extend([ring[j], ring[(j + 1) % len(ring)], centre] for j in range(len(ring)))
    return out_verts, out

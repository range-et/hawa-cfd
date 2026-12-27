def layout(spec: Dict[str, Any], faces: List[str]) -> Tuple[np.ndarray, np.ndarray]:
    n = np.asarray(spec['shape'])
    mask = np.zeros(tuple(n), bool)
    for face in faces:
        i = FACES.index(face)
        index = [slice(None)] * 3
        index[i // 2] = -1 if i % 2 else 0
        mask[tuple(index)] = True
    indices = np.column_stack(np.nonzero(mask))
    return indices, solid_mask(spec)[tuple(indices.T)]

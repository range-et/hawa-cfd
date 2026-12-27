def slice_with_vectors(session: Session, request: Dict[str, Any]) -> Dict[str, Any]:
    """Sample a slice and true 3D velocity vectors from a single atomic session snapshot."""
    axis = int(request.get("axis", 2))
    fields = session.fields(bool(request.get("mean", False)), with_provenance=True)
    shape = fields["pressure"].shape

    if len(shape) == 2:
        coordinates = list(np.ndindex(shape))
        dimensions = list(shape)
    else:
        if axis not in (0, 1, 2):
            raise ValueError("Slice axis must be 0, 1 or 2")
        index = int(request.get("index", shape[axis] // 2))
        if not (0 <= index < shape[axis]):
            raise ValueError("Slice index outside domain")
        remaining = [a for a in range(3) if a != axis]
        coordinates = []
        for i in np.ndindex(tuple(shape[a] for a in remaining)):
            p = [0, 0, 0]
            p[remaining[0]] = i[0]
            p[remaining[1]] = i[1]
            p[axis] = index
            coordinates.append(tuple(p))
        dimensions = [shape[a] for a in remaining]

    name = request.get("field", "speed")
    if name not in ("speed", "pressure", "density"):
        raise ValueError("Slice field must be speed, pressure or density")

    sampled = sample_arrays(fields, coordinates)
    return {
        "shape": dimensions,
        "coordinates": [list(p) + [0] * (3 - len(p)) for p in coordinates],
        "values": [p[name] if p else 0.0 for p in sampled],
        "valid": [p is not None for p in sampled],
        "vectors": [
            list(p["velocity"]) + [0.0] * (3 - len(p["velocity"])) if p else [0.0, 0.0, 0.0]
            for p in sampled
        ],
        "field": name,
        "steps": fields["snapshot"]["steps"],
        "session": fields["snapshot"]["session"],
        "physical_time": fields["snapshot"]["physical_time"],
    }

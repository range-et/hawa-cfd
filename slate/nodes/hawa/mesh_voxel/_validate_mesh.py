def _validate_mesh(geometry: Any, shape: List[int], dx: float, origin: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    if not isinstance(geometry, dict) or set(geometry) != {'vertices_m', 'triangles'}:
        raise ValueError('geometry requires vertices_m and triangles')
    
    vertices = finite_vectors(geometry['vertices_m'], len(geometry['vertices_m']))
    faces = np.asarray(geometry['triangles'])
    
    if not (vertices.ndim == 2 and vertices.shape[1] == 3 and 4 <= len(vertices) <= 26000 and 
            np.isfinite(vertices).all() and faces.ndim == 2 and faces.shape[1] == 3 and 
            4 <= len(faces) <= 52000 and faces.dtype.kind in 'iu' and 
            not np.any(faces < 0) and not np.any(faces >= len(vertices))):
        raise ValueError('finite bounded vertices and integer triangle indices required')
    
    edges = Counter()
    for face in faces:
        for i in range(3):
            a, b = int(face[i]), int(face[(i+1) % 3])
            edges[(a, b)] += 1
    
    if not all(edges[(a, b)] == 1 and edges.get((b, a), 0) == 1 for (a, b) in edges):
        raise ValueError('mesh must be a closed consistently oriented manifold')
    
    triangles = vertices[faces]
    shifted = triangles - vertices[0]
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    
    if not np.isfinite(normals).all() or np.any(np.linalg.norm(normals, axis=1) == 0.0):
        raise ValueError('mesh requires nondegenerate triangles and positive volume')
    
    volume = np.einsum('ij,ij->i', shifted[:, 0], np.cross(shifted[:, 1], shifted[:, 2])).sum() / 6.0
    if not math.isfinite(float(volume)) or volume <= 0.0:
        raise ValueError('mesh requires nondegenerate triangles and positive volume')
    
    upper = origin + (np.array(shape) - 1) * dx
    if np.any(vertices.min(0) < origin + 2.0 * dx) or np.any(vertices.max(0) > upper - 2.0 * dx):
        raise ValueError('mesh requires two clear lattice spacings at every domain face')
    
    return vertices, faces

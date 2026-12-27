def display_solid(fields: Dict[str, Any]) -> np.ndarray:
    solid = fields.get('solid', np.zeros(fields['pressure'].shape, bool))
    nodes = fields.get('boundary_nodes')
    return solid if nodes is None else solid | nodes

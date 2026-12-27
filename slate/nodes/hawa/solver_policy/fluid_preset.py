def fluid_preset(name: Any) -> Dict[str, Any]:
    if not isinstance(name, str):
        raise ValueError('Fluid preset must be air or water')
    
    key = name.strip().lower()
    
    if key == 'air':
        return {
            'name': 'air',
            'label': 'Air (20 C)',
            'viscosity_m2_s': 1.5e-5,
            'density_kg_m3': 1.225
        }
    elif key == 'water':
        return {
            'name': 'water',
            'label': 'Water (20 C)',
            'viscosity_m2_s': 1.0e-6,
            'density_kg_m3': 998.0
        }
    else:
        raise ValueError('Fluid preset must be air or water')

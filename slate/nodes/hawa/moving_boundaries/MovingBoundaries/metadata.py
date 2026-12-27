def metadata(self) -> Dict[str, Any]:
    return {
        'schema': 1,
        'poses': self.poses,
        'loads': self.history[-1]['loads'] if self.history else [],
        'transition_mass_lu': self.transition_mass
    }

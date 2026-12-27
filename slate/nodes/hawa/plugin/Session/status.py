def status(self) -> Dict[str, Any]:
    flow = self.flow
    if flow is None:
        return dict(self.released_status, state=self.state, error=self.error)
    return {
        'session': self.id,
        'state': self.state,
        'steps': flow.i,
        'target': self.target,
        'error': self.error,
        'backend': self.backend.info(),
        'case_hash': self.key,
        'resolution': flow.resolution,
        'physical_time': flow.units.convert_time_to_pu(flow.i),
        'relative_mass_change': self.relative_mass_change,
        'averaging_samples': self.samples,
        'updated': self.updated,
        'quality': self.quality
    }

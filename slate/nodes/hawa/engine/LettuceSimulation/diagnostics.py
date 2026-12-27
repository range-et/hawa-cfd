def diagnostics(self) -> Dict[str, Any]:
    finite = bool(torch.isfinite(self.flow.f).all().cpu())
    positive = bool((self.flow.rho() > 0).all().cpu())
    resolution = self.flow.resolution
    if isinstance(resolution, (list, tuple)):
        resolution = resolution[0] if len(resolution) == 2 and resolution[0] == resolution[1] else resolution
    return {
        'engine': 'hawa-lettuce',
        'engine_version': lt.__version__,
        'case': self.case,
        'backend': self.backend.info(),
        'resolution': resolution,
        'steps': self.flow.i,
        'finite': finite,
        'positive_density': positive,
        'passed': finite and positive,
        'advance_seconds': self.elapsed_seconds
    }

def __call__(self, flow: Any) -> Any:
    self.session.quality = assess(self.session)
    quality = deepcopy(self.session.quality)
    fields = self.session.fields(with_provenance=True)
    field_stamp = fields['snapshot']
    field_stamp['phase'] = PHASE
    result = super().__call__(flow)
    obs = self.history[-1]
    if field_stamp['steps'] != obs['source_step'] or not math.isclose(field_stamp['physical_time'], obs['source_time_s'], rel_tol=1e-12, abs_tol=1e-12):
        raise RuntimeError('Pressure/load capture phase identity mismatch')
    status = {'within-tested-envelope': 'accepted', 'warning': 'warning', 'rejected': 'rejected'}[quality['status']]
    for load in obs['loads']:
        self.load_samples.append(dict(schema=SCHEMA, identity=deepcopy(self.entry['request']['identity']), **load, step=obs['source_step'], time_s=obs['source_time_s'], valid=True, reason='', quality=status))
    origin = np.asarray(self.entry['origin_world_m'])
    basis = np.asarray(self.entry['basis'])
    def pressure(point):
        lattice = ((np.asarray(point) - origin) @ basis.T / self.dx).tolist()
        val = sample_arrays(fields, [lattice])[0]
        return None if val is None else float(val['pressure'])
    if self.entry['probes']:
        plist = sample_probes(self.entry['request'], self.entry['probes'], obs['source_time_s'], pressure)
        for p_item in plist:
            p_item.update(step=obs['source_step'], session=self.session.id, phase=PHASE, quality=status, source_quality=deepcopy(quality))
        self.probe_samples.extend(plist)
    self.last_field = fields
    self.last_quality = quality
    return result

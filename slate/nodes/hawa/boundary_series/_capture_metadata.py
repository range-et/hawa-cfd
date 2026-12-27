def _capture_metadata(spec: Dict[str, Any], recording: Dict[str, Any], faces: List[str], times: Any, source_hash: str, hashes: List[str], qualities: List[Dict[str, Any]], sampling: List[Dict[str, Any]], initial_report: Dict[str, Any], stress_sources: Any, initial_wall: Any) -> Dict[str, Any]:
    offset = float(times[0])
    dt = np.diff(np.asarray(times) - offset)
    meta = dict(
        schema='hawa-boundary-series-2',
        grid=grid_key(spec),
        faces=faces,
        child_geometry_sha256=geometry_key(spec),
        units='m/s; gauge Pa; seconds; metres',
        source=dict(
            manifest_sha256=source_hash,
            frame_sha256=hashes,
            case=recording['case'],
            time_offset_seconds=offset,
            absolute_start_seconds=float(recording['case'].get('time_origin_seconds', 0.0)) + offset,
            physical_model_status=qualities[0].get('physical_model_status', 'not-assessed'),
            numerical_quality_checked_frames=len(qualities)
        ),
        quality=dict(qualities[-1], transfer_eligible=True, transfer_scope='experimental-neutral-nesting'),
        sampling=dict(
            method='trilinear fluid-normalized; neutral-ground extension; linear time; no side/top extrapolation',
            stress_sources=sorted(stress_sources),
            initial=initial_report,
            wall_history='mapped at equal physical sample height' if initial_wall is not None else 'reset from mapped initial velocity; spin-up required',
            ground_extended=max(r['ground_extended'] for r in sampling),
            partial_fluid_stencil=max(r['partial_fluid_stencil'] for r in sampling),
            minimum_fluid_support=min(r['minimum_fluid_support'] for r in sampling),
            max_frame_interval_seconds=float(dt.max()),
            parent_to_child_spacing_ratio=recording['case']['dx'] / spec['dx']
        )
    )
    if initial_wall is not None:
        c = spec['neutral_precursor']
        meta['initial_wall_model'] = dict(
            sample_height_m=(c.get('wall_sample_index', 0) + 0.5) * spec['dx'],
            filter_seconds=c.get('wall_filter_seconds', 0.0)
        )
    return meta

def run_case_command(args: argparse.Namespace) -> int:
    spec_path = Path(args.spec)
    if not spec_path.is_file():
        raise FileNotFoundError('Case spec not found: ' + str(spec_path))
    if spec_path.stat().st_size > MAX_SPEC_BYTES:
        raise ValueError('Case spec exceeds maximum size limit')
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    if not isinstance(spec, dict):
        raise ValueError('Case spec must be a JSON object')
    if args.mesh is not None:
        if 'shape' not in spec or 'dx' not in spec:
            raise ValueError('Case spec requires shape and dx when --mesh is provided')
        domain = {
            'shape': list(spec['shape']),
            'dx': float(spec['dx']),
            'origin_world_m': list(spec.get('origin_world_m', [0.0, 0.0, 0.0])),
        }
        tensors = mesh_to_tensors(args.mesh, domain, curved_walls=bool(args.curved_walls))
        spec['solid'] = tensors['solid']
        spec.pop('wall_links', None)
        if tensors['wall_links'] is not None:
            spec['wall_links'] = tensors['wall_links']
    session = Session(spec, args.device)
    try:
        session.advance(int(args.steps))
        flow = session.flow
        solid_attr = getattr(flow, 'solid', None)
        solid_arr = (
            solid_attr.detach().cpu().numpy()
            if solid_attr is not None
            else np.zeros(tuple(flow.resolution), dtype=bool)
        )
        snapshot = {
            'velocity': flow.u_pu.detach().cpu().numpy(),
            'pressure': flow.p_pu.detach().cpu().numpy(),
            'density': flow.rho_pu.detach().cpu().numpy(),
            'solid': solid_arr,
            'iteration': np.asarray(flow.i, dtype=np.int64),
        }
        passed = session.quality.get('status') != 'rejected'
        report = {
            'hawa_version': __version__,
            'case_hash': session.key,
            'backend': session.backend.info(),
            'steps': int(args.steps),
            'iteration': int(flow.i),
            'quality': session.quality,
            'passed': passed,
            'python': sys.version,
            'architecture': platform.machine(),
            'host': 'headless',
        }
    finally:
        session.release()
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    np.savez_compressed(output / 'fields.npz', **snapshot)
    print(json.dumps(report, indent=2))
    return 0 if passed else 1

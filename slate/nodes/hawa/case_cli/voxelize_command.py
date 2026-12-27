def voxelize_command(args: argparse.Namespace) -> int:
    domain = {
        'shape': list(args.shape),
        'dx': float(args.dx),
        'origin_world_m': list(args.origin),
    }
    result = mesh_to_tensors(args.mesh, domain, curved_walls=bool(args.curved_walls))
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    arrays: Dict[str, Any] = {
        'solid_mask': result['solid_mask'],
        'solid_indices': np.asarray(result['solid'], dtype=np.int64),
    }
    if result['wall_links'] is not None:
        arrays['wall_links'] = np.asarray(result['wall_links'], dtype=np.float64)
    np.savez_compressed(output / 'tensors.npz', **arrays)
    meta = {
        'hawa_version': __version__,
        'mesh': str(args.mesh),
        'shape': result['shape'],
        'dx': result['dx'],
        'origin_world_m': result['origin_world_m'],
        'solid_count': len(result['solid']),
        'curved_walls': bool(args.curved_walls),
        'wall_link_count': len(result['wall_links']) if result['wall_links'] is not None else 0,
    }
    (output / 'metadata.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(meta, indent=2))
    return 0

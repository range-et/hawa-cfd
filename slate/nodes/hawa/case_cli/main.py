def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description='Hawa headless case runner and mesh-to-tensor CLI')
    sub = parser.add_subparsers(dest='command', required=True)

    run_p = sub.add_parser('run', help='Run a JSON case spec headlessly')
    run_p.add_argument('--spec', type=Path, required=True)
    run_p.add_argument('--mesh', type=Path, default=None)
    run_p.add_argument('--curved-walls', action='store_true')
    run_p.add_argument('--device', default='auto')
    run_p.add_argument('--steps', type=int, default=10)
    run_p.add_argument('--output', type=Path, default=Path('results/case'))

    vox_p = sub.add_parser('voxelize', help='Export STL/OBJ mesh to lattice solid tensors')
    vox_p.add_argument('--mesh', type=Path, required=True)
    vox_p.add_argument('--shape', type=int, nargs=3, required=True, metavar=('NX', 'NY', 'NZ'))
    vox_p.add_argument('--dx', type=float, required=True)
    vox_p.add_argument('--origin', type=float, nargs=3, default=[0.0, 0.0, 0.0], metavar=('X', 'Y', 'Z'))
    vox_p.add_argument('--curved-walls', action='store_true')
    vox_p.add_argument('--output', type=Path, default=Path('results/tensors'))

    args = parser.parse_args(argv)
    if args.command == 'voxelize':
        return voxelize_command(args)
    return run_case_command(args)

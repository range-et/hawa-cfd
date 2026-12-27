def _dispatch_save(session: Any, request: Any) -> Dict[str, Any]:
    session.pause()
    path = Path(request['path'])
    path.parent.mkdir(parents=True, exist_ok=True)
    with session.lock, path.open('wb') as out:
        np.savez_compressed(
            out,
            populations=session.flow.f.detach().cpu().numpy(),
            iteration=np.array(session.flow.i),
            spec=np.array(canonical(session.spec)),
            population_storage=np.array('g=f-w' if session.spec.get('neutral_precursor') else 'f'),
            wall_reference=(
                session.solver.rough_floor.filtered.detach().cpu().numpy()
                if hasattr(session.solver, 'rough_floor') and session.solver.rough_floor.filtered is not None
                else np.empty(0)
            ),
            quality=np.array(json.dumps(session.quality)),
            motion_history=np.array(json.dumps(list(session.solver.moving.history) if hasattr(session.solver, 'moving') else [])),
            transition_mass=np.array(session.solver.moving.transition_mass if hasattr(session.solver, 'moving') else 0.0)
        )
    return {'path': str(path)}

def make_v06_session(spec: Dict[str, Any], device: str = "cpu") -> Session:
    """Create a live Hawa Session supporting standard, mrt-v1, and vandriest-v1 collisions."""
    collision_name = spec.get("collision", "regularized")
    if collision_name not in EXTENDED_COLLISIONS:
        return Session(spec, device)
    if collision_name == "vandriest-v1" and spec.get("moving_bodies"):
        raise ValueError("vandriest-v1 does not support moving_bodies because wall distance is static")

    proxy_spec = dict(spec)
    proxy_spec["collision"] = "regularized"
    session = Session(proxy_spec, device)
    tau = session.flow.units.relaxation_parameter_lu

    if collision_name == "mrt-v1":
        session.solver.collision = MRTCollisionV1(tau)
    else:
        session.solver.collision = VanDriestSmagorinskyV1(
            tau,
            dx=float(spec["dx"]),
            viscosity=float(spec["viscosity"]),
            solid=_wall_mask(session, spec),
        )
    session.spec = json.loads(canonical(spec))
    session.key = case_key(session.spec)
    return session

def coefficients(request: Any, force: Any, moment: Any) -> Dict[str, float]:
    req = validate_request(request)
    values = finite_vectors([force, moment], 2)
    ref = req.references
    drag = np.asarray(ref.drag_axis_world)
    lift = np.asarray(ref.lift_axis_world)
    side = np.cross(lift, drag)
    q = 0.5 * ref.density_kg_m3 * ref.speed_m_s * ref.speed_m_s
    d, y, l = np.asarray([drag, side, lift]) @ values[0]
    load_axis = drag if req.load_axis_world is None else np.asarray(req.load_axis_world)
    return finite_result(dict(
        q_pa=q,
        D=float(d),
        Y=float(y),
        L=float(l),
        CD=float(d / (q * ref.area_m2)),
        CY=float(y / (q * ref.area_m2)),
        CL=float(l / (q * ref.area_m2)),
        Cm=float(values[1] @ side / (q * ref.area_m2 * ref.chord_m)),
        load_cell_n=float(values[0] @ load_axis)
    ))

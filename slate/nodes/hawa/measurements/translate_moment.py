def translate_moment(force: Any, moment: Any, old_origin: Any, new_origin: Any) -> List[float]:
    values = finite_vectors([force, moment, old_origin, new_origin], 4)
    new_moment = values[1] + np.cross(values[2] - values[3], values[0])
    return finite_result(new_moment.tolist())

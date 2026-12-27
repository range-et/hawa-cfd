def __call__(self, flow: Any) -> Any:
    value = flow.f.clone()
    value[:, -1] = flow.f[:, -2]
    return value

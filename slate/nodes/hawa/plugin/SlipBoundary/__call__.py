def __call__(self, flow: Any) -> Any:
    return flow.f[self.indices]

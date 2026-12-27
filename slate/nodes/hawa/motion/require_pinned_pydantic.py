def require_pinned_pydantic(expected: Tuple[str, str] = ('2.13.5', '2.46.5')) -> None:
    found = (pydantic.VERSION, pydantic_core.__version__)
    if found != expected:
        raise RuntimeError(
            'pydantic {} with pydantic-core {} was already loaded, probably by another plugin or script. '
            'Hawa requires pydantic 2.13.5 with pydantic-core 2.46.5; restart Rhino before using moving bodies.'.format(*found)
        )

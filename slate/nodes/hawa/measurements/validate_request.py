def validate_request(request: Any) -> Any:
    if isinstance(request, Request):
        request = request.model_dump(by_alias=True)
    return check(Request, request, 'Measurement')

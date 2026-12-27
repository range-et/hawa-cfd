def geometry_key(spec: Dict[str, Any]) -> str:
    grid_key_spec = grid_key(spec)  # type: ignore[name-defined]
    return hashlib.sha256(
        json.dumps(
            dict(
                grid=grid_key_spec,
                solid=sorted(spec.get('solid', [])),
                halo=sorted(spec.get('solid_halo', []))
            ),
            sort_keys=True,
            separators=(',', ':')
        ).encode()
    ).hexdigest()

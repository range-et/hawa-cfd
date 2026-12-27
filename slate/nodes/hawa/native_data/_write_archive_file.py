def _write_archive_file(path: Path, populations: np.ndarray, meta: Dict[str, Any], means: Dict[str, Any], checkpoint: Any) -> None:
    metadata = np.array(json.dumps(meta, allow_nan=False))
    if metadata.nbytes > MAX_METADATA or metadata.nbytes + populations.nbytes + sum(a.nbytes for a in means.values()) + 4096 > MAX_BYTES:
        raise ValueError('Native data exceeds the archive budget')
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='wb', dir=path.parent, prefix='.hawa-data.', suffix='.tmp', delete=False) as out:
            temporary = Path(out.name)
            np.savez_compressed(out, populations=populations, metadata=metadata, **means)
            out.flush()
            os.fsync(out.fileno())
        checkpoint(1)
        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()

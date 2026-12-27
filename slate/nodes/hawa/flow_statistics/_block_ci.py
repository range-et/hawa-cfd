def _block_ci(u: np.ndarray) -> Tuple[int, Any]:
    blocks = min(8, len(u) // 4)
    length = len(u) // blocks
    batch = np.array([u[i * length:(i + 1) * length].mean(0) for i in range(blocks)])
    critical = (12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365)[blocks - 2] if blocks >= 2 else None
    ci = critical * batch.std(0, ddof=1) / np.sqrt(blocks) if blocks >= 2 else None
    return blocks, ci

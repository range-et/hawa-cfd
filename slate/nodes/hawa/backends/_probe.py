def _probe(device: torch.device) -> None:
    with torch.no_grad():
        x = torch.arange(16, dtype=torch.float32, device=device).reshape(4, 4)
        y = torch.roll(x, (1, -1), (0, 1))
        actual = torch.where(y >= 0, y * 0.5, y).sum().cpu().item()
        if abs(actual - 60.0) > 1e-5:
            raise RuntimeError('Device operation probe returned incorrect results')

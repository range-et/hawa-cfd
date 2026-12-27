def _wall_corrections(self, f: Any) -> Tuple[Dict[int, Any], torch.Tensor]:
    corrections: Dict[int, Any] = {}
    if hasattr(self, 'link_masks'):
        masks = self.link_masks[0]
        normal = int(np.flatnonzero(np.all(self.e == [0, 0, 1], axis=1))[0])
        corrections[normal] = torch.zeros_like(self.impulse[0])
        for axis in (0, 1):
            diagonal = [q for q, e in enumerate(self.e) if e[2] == 1 and abs(e[axis]) == 1]
            available = sum(masks[q].to(f.context.dtype) for q in diagonal)
            for q in diagonal:
                value = self.e[q, axis] * self.impulse[axis] * masks[q] * masks[normal] / available.clamp_min(1)
                corrections[q] = value
                corrections[normal] -= value
        applied = torch.zeros_like(self.impulse)
        for q, v in corrections.items():
            for a in (0, 1):
                applied[a] += int(self.e[q, a]) * v
    else:
        applied = self.impulse
    return corrections, applied

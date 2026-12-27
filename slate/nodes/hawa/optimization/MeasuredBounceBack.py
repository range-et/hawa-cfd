class MeasuredBounceBack(lt.BounceBackBoundary):
    links: List[Tuple[int, Any, torch.Tensor]]
    history: deque

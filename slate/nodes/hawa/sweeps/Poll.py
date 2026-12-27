class Poll(CallbackIdentity):
    state: Literal['queued', 'running', 'paused', 'completed', 'failed', 'cancelled', 'rejected']
    result: Optional[SweepResult] = None
    reason: StrictStr = ''

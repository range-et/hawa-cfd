def poll(self, handle: str) -> Dict[str, Any]:
    run = self._run(handle)
    with run.condition:
        return dict(
            state=run.state,
            candidate_id=run.entry['candidate']['candidate_id'],
            generation=run.generation,
            reason=run.reason,
            result=deepcopy(run.result)
        )

def results(self, candidate_id: str, generation: int) -> Any:
    with self._lock:
        return deepcopy(self._results.get((candidate_id, generation)))

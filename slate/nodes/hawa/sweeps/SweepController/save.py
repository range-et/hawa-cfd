def save(self) -> List[Dict[str, Any]]:
    return deepcopy(self._candidates)

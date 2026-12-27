@property
def records(self) -> List[Dict[str, Any]]:
    return deepcopy(self._records)

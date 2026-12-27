def snapshot(self) -> Dict[str, Any]:
    with self.condition:
        return {
            'job': self.id,
            'key': self.key,
            'state': self.state,
            'steps': self.steps,
            'target': self.target,
            'error': self.error,
            'result': copy.deepcopy(self.result)
        }

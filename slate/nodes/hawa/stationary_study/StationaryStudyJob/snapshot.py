def snapshot(self, selected_candidate: Any = None) -> Dict[str, Any]:
    with self.condition:
        value = super().snapshot()
        value['progress'] = deepcopy(self.progress)
        value['cleanup'] = deepcopy(self.cleanup)
        if selected_candidate is not None:
            if type(selected_candidate) is not int or not (0 <= selected_candidate < self.target):
                raise ValueError('Selected candidate index outside study')
            if self.state == 'completed' and self.result is not None:
                value['result']['selected'] = deepcopy(self.details.get('study-{:03d}'.format(selected_candidate)))
        return value

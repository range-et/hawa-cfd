def run(self) -> None:
    if self._mode in ('cancelled', 'disposed'):
        raise ValueError('Create a new controller to restart a stopped sweep')
    if self._mode == 'paused':
        self.resume()
    else:
        self._mode = 'running'

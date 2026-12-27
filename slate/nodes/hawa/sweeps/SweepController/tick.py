def tick(self) -> None:
    if self._pending is not None:
        self._drain()
        return
    if self._handle is not None:
        self._poll_active()
        return
    if self._mode != 'running':
        return
    index = next((i for i, r in enumerate(self._records) if r['state'] == 'queued'), None)
    if index is None:
        return
    self._active = index
    try:
        handle = self._executor.start(deepcopy(self._candidates[index]), self.generation)
        if handle is None:
            raise ValueError('start must return a resource handle')
        self._handle = handle
        self._records[index]['state'] = 'running'
    except Exception as exc:
        self._records[index].update(state='failed', reason='start failed: ' + str(exc))
        self._active = None

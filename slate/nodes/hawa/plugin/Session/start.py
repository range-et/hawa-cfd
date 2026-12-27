def start(self, target: Any) -> None:
    if type(target) is not int or target < 0:
        raise ValueError('Target steps must be a nonnegative integer')
    with self.lifecycle:
        if self.release_requested or self.flow is None:
            raise ValueError('Session is closing or closed')
        if self.spec.get('boundary_field') and float(self.flow.units.convert_time_to_pu(target)) > self.spec['boundary_field']['end_time'] + 1e-10:
            raise ValueError('Target exceeds boundary time coverage')
        if self.state == 'resetting':
            raise ValueError('Wait for reset to finish before resuming')
        self.target = target
        self.stop.clear()
        self.error = None
        self.state = 'running'
        if self.thread is not None and self.thread.is_alive():
            return

        def work():
            try:
                while True:
                    with self.lifecycle:
                        if self.stop.is_set() or self.flow.i >= self.target:
                            if self.state != 'resetting':
                                self.state = 'completed' if self.flow.i >= self.target else 'paused'
                            self.thread = None
                            return
                        count = min(5, self.target - self.flow.i)
                    self.advance(count)
            except Exception as exc:
                with self.lifecycle:
                    self.error = str(exc)
                    self.state = 'failed'
                    self.thread = None

        self.thread = threading.Thread(target=work, name='Hawa ' + self.id[:8], daemon=True)
        self.thread.start()

def work(self) -> None:
    controller = executor = None
    try:
        self.checkpoint(0, 'preparing')
        entries = prepare(self.request, self.checkpoint)
        self.checkpoint(0)
        executor = CpuSweepExecutor(entries)
        controller = SweepController([entry['candidate'] for entry in entries.values()], executor, generation=self.request['generation'])
        controller.run()
        while controller.state not in ('completed', 'cancelled', 'disposed'):
            with self.condition:
                if self.cancelled:
                    controller.cancel()
                elif self.paused:
                    controller.pause()
                else:
                    controller.resume()
                controller.tick()
                records = controller.records
                for record in records:
                    record['CM'] = None
                self.steps = sum(r['state'] in ('completed', 'failed', 'rejected', 'cancelled') for r in records)
                paused = self.paused and all(r['state'] != 'running' for r in records)
                self.state = 'cancelling' if self.cancelled else ('paused' if paused else 'pausing' if self.paused else 'running')
                self.progress = dict(records=records, plots={name: plot_segments(records, name) for name in ('cl_alpha', 'cd_alpha', 'cl_cd')})
            time.sleep(0.01)
        self._collect_results(entries, executor)
        with self.condition:
            if self.cancelled:
                raise Cancelled('Stationary study cancelled')
            self.result = self.progress
            self.state = 'completed'
    except Cancelled:
        with self.condition:
            self.state = 'cancelled'
    except Exception as exc:
        with self.condition:
            self.error, self.state = str(exc), 'failed'
    finally:
        if controller is not None:
            controller.dispose()
            while controller.state == 'draining':
                controller.tick()
                time.sleep(0.01)
        with self.condition:
            self.cleanup = None if executor is None else executor.audit()
            if self.state != 'completed' or self.disposed:
                self._release_frames()
                self.result = None

def control(self, action: Any) -> None:
    with self.condition:
        if action == 'close':
            self.disposed = True
            self.cancelled = True
            self.result = None
            self.condition.notify_all()
            if self.session is not None:
                if hasattr(self.session, 'lifecycle'):
                    with self.session.lifecycle:
                        self.session.release_requested = True
                self.session.stop.set()
            if (self.request.get('kind') != 'stationary_study' and 
                self.state in ('completed', 'cancelled', 'failed') and 
                not self.cleanup_pending):
                try:
                    self.cleanup_pending = True
                    threading.Thread(target=self.release_owned_session, name='Hawa job cleanup', daemon=True).start()
                except Exception:
                    self.cleanup_pending = False
                    raise
        elif self.state in ('completed', 'cancelled', 'failed'):
            return
        elif action == 'pause':
            self.paused = True
            if self.state != 'paused':
                self.state = 'pausing'
        elif action == 'resume':
            self.paused = False
            self.condition.notify_all()
        elif action == 'cancel':
            self.cancelled = True
            self.state = 'cancelling'
            self.condition.notify_all()
        else:
            raise ValueError('Job control: pause, resume, cancel or close')

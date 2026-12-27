def release(self) -> None:
    with MPS_LOCK, self.lock, self.release_lock:
        if self.flow is not None:
            self.released_status = self.status()
        device_type = self.backend.device.type if self.backend is not None else None
        self.flow = self.solver = self.initial_f = self.initial_wall_velocity = None
        self.mean_u = self.mean_p = self.mean_rho = None
        gc.collect()
        if device_type == 'mps' and torch.backends.mps.is_available():
            torch.mps.synchronize()
            torch.mps.empty_cache()

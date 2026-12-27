def build(self, spec: Any, device: Any) -> None:
    import json
    import threading
    import time
    import uuid
    import torch

    self.spec = json.loads(canonical(spec))
    self.key = case_key(self.spec)
    self.backend, self.flow, self.solver = make_solver(spec, device)
    self.id = str(uuid.uuid4())
    self.lock = MPS_LOCK if self.backend.device.type == 'mps' else threading.RLock()
    self.lifecycle = threading.RLock()
    self.stop = threading.Event()
    self.thread = None
    self.close_pending = False
    self.release_requested = False
    self.release_lock = threading.Lock()
    self.released_status = None
    self.state = 'ready'
    self.error = None
    self.target = 0
    self.initial_mass = float(self.flow.rho().sum().cpu())
    self.relative_mass_change = 0.0
    self.initial_f = self.flow.f.clone()
    wall = getattr(self.solver, 'rough_floor', None)
    self.initial_wall_velocity = (wall.filtered.detach().clone() if wall is not None and wall.filtered is not None else None)
    self.mean_u = None
    self.samples = 0
    self.updated = time.time()
    import hawa.quality as _quality
    self.quality = _quality.assess(self)

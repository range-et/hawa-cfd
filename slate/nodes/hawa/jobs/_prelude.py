DEVICE_SLOT = threading.Semaphore(1)
# Only Apple's MPS backend needs one thread at a time across jobs and sessions.
SHARE_DEVICE_LOCK = torch.backends.mps.is_available()
JOBS: Dict[str, Any] = {}
LOCK = threading.Lock()

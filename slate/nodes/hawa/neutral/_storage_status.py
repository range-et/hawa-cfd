def _storage_status(share: Any, qualified: bool) -> str:
    if share is None:
        return 'no-strain'
    if share < 0.5:
        return 'below-storage-precision'
    return 'resolved' if qualified else 'indeterminate-device-arithmetic'

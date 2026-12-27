class DeviceLock:
    """Re-entrant lock handed over in arrival order.

    A session stepping in a loop releases and retakes it every chunk; with an
    ordinary lock it can retake it before a waiting thread wakes, so other
    device work and field reads could wait for the whole run.
    """

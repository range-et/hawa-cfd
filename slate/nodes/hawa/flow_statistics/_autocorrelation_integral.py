def _autocorrelation_integral(fluct: np.ndarray, dt_mean: float) -> np.ndarray:
    autocorrelation = np.fft.irfft(
        np.abs(np.fft.rfft(fluct, n=2 * len(fluct), axis=0)) ** 2,
        n=2 * len(fluct),
        axis=0
    )[:len(fluct)]
    integral = np.zeros((fluct.shape[1], 3))
    for probe in range(fluct.shape[1]):
        for component in range(3):
            r = autocorrelation[:, probe, component]
            if r[0] <= 1e-25:
                continue
            r = r / r[0]
            negative = np.flatnonzero(r <= 0)
            end = int(negative[0]) if len(negative) else len(r) // 2
            integral[probe, component] = dt_mean * float(np.sum((r[:end] + r[1:end + 1]) * 0.5))
    return integral

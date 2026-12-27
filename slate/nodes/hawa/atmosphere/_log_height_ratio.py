def _log_height_ratio(height: Any, roughness: float) -> Any:
    import math
    import numpy as np
    
    with np.errstate(divide='ignore'):
        return np.logaddexp(0.0, np.log(height) - math.log(roughness))

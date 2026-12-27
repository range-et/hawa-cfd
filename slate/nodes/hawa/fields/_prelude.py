FRAMES = OrderedDict()
LOCK = threading.Lock()
MAX_BYTES = 256 * 1024 ** 2
CUBE = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]])
TETRA = [(0, 5, 1, 6), (0, 1, 2, 6), (0, 2, 3, 6), (0, 3, 7, 6), (0, 7, 4, 6), (0, 4, 5, 6)]
CORNER = np.zeros((2, 2, 2), int)
CORNER[tuple(CUBE.T)] = np.arange(8)

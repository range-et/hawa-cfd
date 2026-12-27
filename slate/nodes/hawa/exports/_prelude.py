MAX_ROWS = 250000
HEADER = ['i', 'j', 'k', 'x', 'y', 'z', 'solid', 'boundary_node', 'valid', 'u_domain', 'v_domain', 'w_domain', 'pressure', 'density']
MARKER = 'hawa-field-csv-1'
PROBE_HEADER = ['probe_index', 'i', 'j', 'k', 'x', 'y', 'z', 'valid', 'u_domain', 'v_domain', 'w_domain', 'pressure', 'density', 'speed']
LOAD_HEADER = ['sample_index', 'body_id', 'local_time', 'absolute_time', 'pivot_x', 'pivot_y', 'pivot_z', 'valid', 'force_x_domain', 'force_y_domain', 'force_z_domain', 'torque_x_domain', 'torque_y_domain', 'torque_z_domain', 'power']
DESTINATIONS = set()
DESTINATION_LOCK = threading.Lock()

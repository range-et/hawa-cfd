def coordinator(simulation: Any) -> StepCoordinator:
    if not hasattr(simulation, 'boundary_step'):
        simulation.boundary_step = StepCoordinator(simulation)
        simulation._collide_and_stream = simulation.boundary_step
    return simulation.boundary_step

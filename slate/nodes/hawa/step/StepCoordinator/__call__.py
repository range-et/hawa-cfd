def __call__(self, *args: Any) -> None:
    diagnostic = getattr(self.simulation, 'general_boundary', None)
    
    def mass() -> torch.Tensor:
        return self.simulation.flow.rho()[0][~self.simulation.flow.solid].sum()
    
    if diagnostic is not None:
        before = mass()
    
    self.simulation._collide()
    
    if diagnostic is not None:
        collided = mass()
    
    for cb in self.after_collision:
        cb()
    
    self.simulation._stream()
    
    if diagnostic is not None:
        streamed = mass()
    
    for cb in self.after_stream:
        cb()
    
    if diagnostic is not None:
        after = mass()
        diagnostic.report.update(
            fluid_mass_lu=float(after.cpu()),
            storage_change_lu=float((after - before).cpu()),
            collision_change_lu=float((collided - before).cpu()),
            streaming_exchange_lu=float((streamed - collided).cpu()),
            reconstruction_change_lu=float((after - streamed).cpu()),
            mass_accounting_scope='per-step fluid-population accounting; streaming includes solid reservoirs and external wrap subsequently reconstructed; not a physical flux conservation test'
        )

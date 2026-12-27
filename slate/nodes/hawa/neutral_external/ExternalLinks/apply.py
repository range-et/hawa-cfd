def apply(self) -> None:
    f = self.f
    out = f.f.reshape(19, -1)
    mapped_pressure = None
    if self.mapped is not None:
        velocity, pressure = self.mapped.at(float(f.units.convert_time_to_pu(f.i + 1)))
        self.velocity = f.units.convert_velocity_to_lu(velocity)
        mapped_pressure = f.units.convert_pressure_to_lu(pressure) / f.stencil.cs ** 2
    target_u, target_delta, incoming, exchange = self._reconstruct_links(f, out, mapped_pressure)
    nodal_exchange = self._regularize_exterior(f, out, target_u, target_delta, mapped_pressure)
    exchange = exchange + nodal_exchange
    f.f[:, f.solid] = 0
    fluid = ~f.solid
    storage = (f.f[:, fluid] - self.saved[:, fluid.reshape(-1)]).sum(0).sum()
    values = torch.stack((incoming, exchange, storage, storage - exchange)).detach().cpu().tolist()
    self.report.update(
        incoming_open_links=int(values[0]),
        external_mass_exchange_lu=values[1],
        fluid_storage_change_lu=values[2],
        mass_budget_residual_lu=values[3],
        regularized_exterior_nodes=len(self.fd_nodes),
        nodal_mass_exchange_lu=float(nodal_exchange.detach().cpu())
    )

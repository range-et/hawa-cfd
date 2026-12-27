def step(self, *args: Any) -> None:
    f = self.flow
    self.update((f.i + 1) * self.dt)
    self.sim._collide()
    post = f.f
    rho = f.rho()[0]
    forces, torques, corrections = [], [], []
    gap = torch.zeros((), dtype=torch.bool, device=f.context.device)
    for k, (sdf, mask, state) in enumerate(zip(self.distances, self.masks, self.poses)):
        f_k, t_k, g_k, body_corrs = self._step_body(k, sdf, mask, state, post, rho)
        forces.append(f_k)
        torques.append(t_k)
        corrections.extend(body_corrs)
        gap |= g_k
    if bool(gap.cpu()):
        raise ValueError('Moving wall has an unresolved narrow gap; refine the grid')
    self.sim._stream()
    for op, msk, value in corrections:
        f.f[op][msk] = value
    scale = self.spec.get('density', 1.225) * self.dx ** 4 / self.dt ** 2
    loads = []
    for body, pose, force_k, torque_k in zip(self.bodies, self.poses, forces, torques):
        force = force_k.cpu().numpy() * scale
        torque = torque_k.cpu().numpy() * scale * self.dx
        power = float(force @ np.asarray(pose['velocity']) + torque @ np.asarray(pose['omega']))
        loads.append({'id': body['id'], 'force': force.tolist(), 'torque': torque.tolist(), 'power': power})
    self.history.append({'time': (f.i + 1) * self.dt, 'loads': loads})

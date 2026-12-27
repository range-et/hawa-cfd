def _init_moment_projections(self, f: Any, plan: Dict[str, Any], e: np.ndarray, shape: Tuple[int, ...], bq: np.ndarray, bi: np.ndarray, ix: np.ndarray, donor_indices: np.ndarray) -> None:
    device = f.context.device
    nodes, first = np.unique(ix, return_index=True)
    xyz = np.array(np.unravel_index(nodes, shape))
    protected = np.zeros((19, len(nodes)), bool)
    if len(bi):
        selected = np.isin(bi, nodes)
        protected[bq[selected], np.searchsorted(nodes, bi[selected])] = True
    for side, z in enumerate((0, shape[2] - 1)):
        protected |= (xyz[2] == z)[None] & plan['wall_masks'][side][:, xyz[0], xyz[1]]
    A = np.vstack((np.ones(19), e.T)).astype(float)
    weights = (~protected).T * np.asarray(f.stencil.w)[None]
    matrices = np.einsum('aq,nq,bq->nab', A, weights, A)
    if len(nodes) and np.any(np.linalg.cond(matrices) > 1e8):
        raise ValueError('Exterior/wall intersection cannot satisfy independent fluid moments')
    projection = np.einsum('nq,qa,nab->nqb', weights, A.T, np.linalg.inv(matrices))
    second = np.array([e[:, i] * e[:, j] for i, j in ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2))], float)
    nullspace = np.eye(19)[None] - projection @ A
    metric = (nullspace * weights[:, None, :]) @ nullspace.transpose(0, 2, 1)
    stress_projection = metric @ second.T @ np.linalg.pinv(second[None] @ metric @ second.T, rcond=1e-12)
    self.fd_nodes = torch.tensor(nodes, device=device)
    self.donor_complete = torch.tensor(~np.isin(donor_indices, nodes), device=device)
    self.fd_columns = torch.tensor(first, device=device)
    self.protected = torch.tensor(protected, device=device)
    self.projection = f.context.convert_to_tensor(projection)
    self.moments = f.context.convert_to_tensor(A)
    self.second_moments = f.context.convert_to_tensor(second)
    self.stress_projection = f.context.convert_to_tensor(stress_projection)
    self.Q = torch.einsum('qa,qb->qab', f.torch_stencil.e, f.torch_stencil.e) - torch.eye(3, device=device, dtype=f.context.dtype)[None] / 3

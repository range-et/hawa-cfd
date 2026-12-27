def _init_link_geometry(self, f: Any, plan: Dict[str, Any], e: np.ndarray, opposite: np.ndarray, shape: Tuple[int, ...]) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    def gather(kind):
        indices = np.concatenate([row[kind] for row in plan['links']])
        q = np.concatenate([np.full(len(row[kind]), qq, dtype=int) for qq, row in enumerate(plan['links'])])
        return q, indices

    device = f.context.device
    bq, bi = gather('body')
    q, ix = gather('external')

    self.body_q = torch.tensor(bq, device=device)
    self.body_ix = torch.tensor(bi, device=device)
    self.body_opposite = torch.tensor(opposite[bq], device=device)
    self.q = torch.tensor(q, device=device)
    self.ix = torch.tensor(ix, device=device)
    self.opposite = torch.tensor(opposite[q], device=device)

    owner = np.concatenate([row['owner'] for row in plan['links']])
    coords = np.array(np.unravel_index(ix, shape))
    donors = coords.copy()
    velocity = np.zeros((3, len(ix)))
    self.active_faces = []

    c = f.spec['neutral_precursor']
    import hawa.boundary_series as _bs

    for face, condition in enumerate(self.faces):
        mask = owner == face
        if not mask.any():
            continue
        self.active_faces.append((face, condition, torch.tensor(mask, device=device)))
        donors[face // 2, mask] += 1 if face % 2 == 0 else -1
        v = np.array(condition.get('velocity', [0.0, 0.0, 0.0]))
        if condition.get('profile') == 'neutral':
            velocity[:, mask] = neutral_profile(
                (coords[2, mask] + 0.5) * f.spec['dx'],
                v,
                c['reference_height_m'],
                c['roughness_length_m']
            ).T
        else:
            velocity[:, mask] = v[:, None]

    donor_indices = np.ravel_multi_index(donors, shape)
    solid = f.solid.detach().cpu().numpy().ravel()
    donor_indices = np.where(solid[donor_indices], ix, donor_indices)

    self.donor = torch.tensor(donor_indices, device=device)
    self.velocity = f.units.convert_velocity_to_lu(f.context.convert_to_tensor(velocity))
    self.mapped = _bs.BoundarySeries(f, ix) if f.spec.get('boundary_field') else None
    self.column = torch.arange(len(ix), device=device)

    return bq, bi, ix, donor_indices

@classmethod
def lattice(cls, fields: Dict[str, Any], meta: Dict[str, Any], name: str, checkpoint: Any = None) -> Any:
    from hawa.fields import display_solid, scalar, validity_mask
    if checkpoint is None:
        checkpoint = lambda _n: None
    view = cls.__new__(cls)
    flat = fields['pressure'].ndim == 2
    lift = (lambda a: a[..., None] if flat else a)
    velocity = fields['velocity']
    if flat:
        velocity = np.concatenate([velocity, np.zeros((1,) + velocity.shape[1:])])[..., None]
    invalid = lift(validity_mask(fields, name))
    view.origin = np.zeros(3)
    view.basis = np.eye(3)
    view.dx = 1.0
    view.checkpoint = checkpoint
    view.name = name
    view.rows = [dict(
        order=0,
        fields=dict(velocity=velocity),
        meta=meta,
        origin=np.zeros(3),
        basis=np.eye(3),
        dx=1.0,
        values=lift(scalar(fields, name, meta['case'])),
        invalid=invalid,
        display=lift(display_solid(fields)),
        blocked=np.argwhere(invalid),
        shape=np.array(invalid.shape),
        flat=flat
    )]
    view.meta = dict(meta, collection=dict(domains=1, selection='one frame in lattice coordinates'))
    return view

class Body(Payload):
    """One prescribed-motion body; Motion Case removes Grasshopper's domain_key."""
    kind: Literal['Body'] = Field('Body', description='Grasshopper object tag')
    id: Annotated[StrictStr, Field(min_length=1)]
    pivot: Vector = Field(description='Rotation pivot at time zero, m')
    motion: Motion = Field(default_factory=Motion)
    geometry: Annotated[
        Union[Annotated[Sphere, Tag('sphere')], Annotated[Cylinder, Tag('cylinder')], Annotated[Sdf, Tag('sdf')]],
        Discriminator(geometry_type, custom_error_type='geometry_type', custom_error_message='use type sphere, cylinder or sdf'),
    ]

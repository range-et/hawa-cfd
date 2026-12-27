class OpenFoamCaseBundle(OpenFoamPayload):
    schema_: Literal["hawa-openfoam-case-1"] = Field(alias="schema")
    case_id: Identifier
    description: Identifier
    dimensions: Literal[2, 3]
    domain_origin_m: Vector
    domain_size_m: PositiveVector
    density_kg_m3: Positive
    kinematic_viscosity_m2_s: Positive
    reference_speed_m_s: Positive
    reference_length_m: Positive
    initial_velocity_m_s: Vector
    pressure_reference_pa: StrictFloat = 0.0
    boundaries: Annotated[List[OpenFoamPatch], Field(min_length=6, max_length=6)]
    probes: Annotated[List[OpenFoamProbe], Field(min_length=1)]
    pressure_pairs: List[PressurePair] = Field(default_factory=list)
    mesh: OpenFoamMeshSpec
    provenance: Dict[StrictStr, StrictStr] = Field(default_factory=dict)

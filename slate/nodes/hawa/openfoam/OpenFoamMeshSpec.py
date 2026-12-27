class OpenFoamMeshSpec(OpenFoamPayload):
    cells: CellCounts
    solver: Literal["simpleFoam", "icoFoam"] = "simpleFoam"
    max_iterations: Annotated[StrictInt, Field(ge=1, le=20000)] = 1000
    residual_tolerance: Positive = 1e-9
    delta_t: Positive = 1.0
    p_ref_cell: Optional[Annotated[StrictInt, Field(ge=0)]] = None
    p_ref_value: StrictFloat = 0.0

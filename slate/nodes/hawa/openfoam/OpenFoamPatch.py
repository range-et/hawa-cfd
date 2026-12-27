class OpenFoamPatch(OpenFoamPayload):
    id: Identifier
    face: Literal["x-", "x+", "y-", "y+", "z-", "z+"]
    condition: OpenFoamBoundaryCondition

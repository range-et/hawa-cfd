SCHEMA = "hawa-openfoam-case-1"
ADAPTER_VERSION = "0.1.0"
Identifier = Annotated[StrictStr, Field(min_length=1)]
GridCount = Annotated[StrictInt, Field(ge=1, le=2000)]
PositiveVector = Annotated[List[Positive], Field(min_length=3, max_length=3)]
CellCounts = Annotated[List[GridCount], Field(min_length=3, max_length=3)]
_UNSUPPORTED_SPEC_KEYS = ("moving_bodies", "refinement_lower", "neutral_precursor", "boundary_field", "wall_links", "solid", "roughness", "porous", "free_surface")
_FOAM_HEADER = ("FoamFile\n{{\n    version     2.0;\n    format      ascii;\n    class       {cls};\n    object      {obj};\n}}\n")
_FACE_META = {"x-": ("xMin", 0, 0, "(0 4 7 3)"), "x+": ("xMax", 0, 1, "(1 2 6 5)"), "y-": ("yMin", 1, 0, "(0 1 5 4)"), "y+": ("yMax", 1, 1, "(3 7 6 2)"), "z-": ("zMin", 2, 0, "(0 3 2 1)"), "z+": ("zMax", 2, 1, "(4 5 6 7)")}
_REQUIRED_TOOLS = ("blockMesh", "checkMesh", "simpleFoam", "icoFoam", "postProcess")
